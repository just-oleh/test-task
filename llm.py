"""Єдина точка виклику LLM. Усі провайдери мають OpenAI-сумісний API,
тому змінюються лише адреса, ключ і назва моделі (через .env).
Підтримує автоматичне визначення доступних моделей, таймаути та коректну обробку хвилинних (TPM/ITPM/RPM) і денних (TPD) лімітів."""
import os, json, re, time, hashlib, sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
CACHE = Path(".cache")
CACHE.mkdir(exist_ok=True)

# провайдер: (адреса, змінна з ключем, модель за замовчуванням, пріоритетні запасні моделі)
PROVIDERS = {
    "groq": (
        "https://api.groq.com/openai/v1",
        "GROQ_API_KEY",
        "llama-3.3-70b-versatile",
        [
            "llama-3.3-70b-versatile",
            "qwen/qwen3-32b",
            "llama-3.1-8b-instant",
        ],
    ),
    "gemini": (
        "https://generativelanguage.googleapis.com/v1beta/openai/",
        "GEMINI_API_KEY",
        "gemini-2.5-flash",
        [
            "gemini-2.5-flash",
        ],
    ),
    "openrouter": (
        "https://openrouter.ai/api/v1",
        "OPENROUTER_API_KEY",
        "meta-llama/llama-3.3-70b-instruct:free",
        [
            "meta-llama/llama-3.3-70b-instruct:free",
            "qwen/qwen3-32b:free",
        ],
    ),
}

# Стан поточної сесії
_dead_models = set()     # set[(provider, model)] — моделі з 404 або вичерпаним денним лімітом (TPD/RPD)
_cooldown_until = {}     # dict[(provider, model), float] — тимчасовий хвилинний ліміт (TPM/ITPM/RPM)
_active_pair = None      # tuple[provider, model] | None
_used_models = []        # list[str] — у порядку першого використання в сесії
_clients = {}            # dict[provider, OpenAI]
_discovered = {}         # dict[provider, list[str] | None]
last_cached = False      # True, якщо останній виклик complete_json взято з дискового кешу


def reset_session_state():
    """Скидає стан сесії перед новим прогоном."""
    global _active_pair, last_cached
    _dead_models.clear()
    _cooldown_until.clear()
    _used_models.clear()
    _discovered.clear()
    _active_pair = None
    last_cached = False


def used_models():
    """Повертає список моделей у форматі provider/model, використаних у поточній сесії."""
    return list(_used_models)


def provider():
    return os.getenv("LLM_PROVIDER", "groq").lower()


def is_mock():
    p = provider()
    if p == "mock":
        return True
    if os.getenv(PROVIDERS.get(p, ("", "NONE", "", []))[1], ""):
        return False
    return not any(os.getenv(env, "") for _, env, _, _ in PROVIDERS.values())


def model_name():
    if _active_pair:
        return _active_pair[1]
    return os.getenv("LLM_MODEL") or PROVIDERS.get(provider(), ("", "", "mock", []))[2]


def _record_used(prov, model):
    tag = f"{prov}/{model}"
    if tag not in _used_models:
        _used_models.append(tag)


def _client(prov=None):
    prov = prov or provider()
    if prov not in _clients:
        from openai import OpenAI
        base, env, _, _ = PROVIDERS[prov]
        # timeout=35.0: не даємо SDK зависати на 10 хвилин при збої з'єднання чи довгій відповіді моделі
        _clients[prov] = OpenAI(base_url=base, api_key=os.environ[env], max_retries=0, timeout=35.0)
    return _clients[prov]


def available_models(client=None):
    client = client or _client()
    return [m.id.removeprefix("models/") for m in client.models.list().data]


def _discover_provider_models(prov):
    """Запитує реальний список дозволених моделей у провайдера (щоб не натикатися на 404)."""
    if prov in _discovered:
        return _discovered[prov]
    try:
        raw = available_models(_client(prov))
        skip = (
            "whisper", "tts", "guard", "embed", "moderation", "vision-preview", "orpheus",
            "imagen", "veo", "image", "banana", "live", "transcribe", "audio",
            "aqa", "robotics", "computer-use", "deep-research",
        ) + (("gemma",) if prov == "gemini" else ())
        chat_models = [m for m in raw if not any(s in m.lower() for s in skip)]
        _discovered[prov] = chat_models
        return chat_models
    except Exception:
        _discovered[prov] = None
        return None


def _candidate_chain():
    """Формує список (provider, model) з урахуванням реально доступних моделей у кабінеті."""
    primary = provider()
    order = [primary] + [p for p in PROVIDERS if p != primary]
    chain = []
    seen = set()

    for prov in order:
        if prov not in PROVIDERS:
            continue
        _, env, default_m, fallbacks = PROVIDERS[prov]
        if not os.getenv(env, ""):
            continue

        live = _discover_provider_models(prov)
        preferred = []
        if prov == primary and os.getenv("LLM_MODEL"):
            preferred.append(os.getenv("LLM_MODEL"))
        else:
            preferred.append(default_m)
        preferred.extend(fallbacks)

        if live is not None:
            low_prio = ("allam", "compound")
            ordered_live = [m for m in live if not any(lp in m.lower() for lp in low_prio)] + [
                m for m in live if any(lp in m.lower() for lp in low_prio)
            ]
            models = [m for m in preferred if m in ordered_live] + [m for m in ordered_live if m not in preferred]
        else:
            models = preferred

        for m in models:
            if m and (prov, m) not in seen:
                seen.add((prov, m))
                chain.append((prov, m))
    return chain


def _parse_retry_seconds(err_text):
    """Витягує час очікування з повідомлення 429 (наприклад, 'try again in 10.5s' або '1m15s')."""
    low = err_text.lower()
    m = re.search(r"try again in\s+(?:(\d+)h)?(?:(\d+)m)?(\d+(?:\.\d+)?)s", low)
    if m:
        hours = int(m.group(1) or 0)
        mins = int(m.group(2) or 0)
        secs = float(m.group(3) or 0)
        return hours * 3600 + mins * 60 + secs
    m_ms = re.search(r"try again in\s+(\d+(?:\.\d+)?)ms", low)
    if m_ms:
        return float(m_ms.group(1)) / 1000.0
    return None


def _is_daily_limit(err_text, wait_sec):
    """True, якщо вичерпано саме денний ліміт (TPD/RPD/quota) або чекати > 3 хвилин."""
    clean = re.sub(r"https?://\S+", "", err_text.lower())
    if any(k in clean for k in ("per minute", "(tpm)", "(itpm)", "(otpm)", "(rpm)")):
        return False
    if any(k in clean for k in ("tokens per day", "requests per day", "(tpd)", "(rpd)", "exceeded your current quota", "insufficient_quota")):
        return True
    if wait_sec is not None and wait_sec > 180:
        return True
    return False


def _parse_json(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            return json.loads(m.group(0))
        raise


def _call_once(prov, model, msgs):
    client = _client(prov)
    try:
        r = client.chat.completions.create(
            model=model,
            messages=msgs,
            temperature=0.2,
            response_format={"type": "json_object"},
        )
    except Exception as e:
        low = str(e).lower()
        if any(k in low for k in ("429", "404", "does not exist", "not found", "rate_limit", "too many requests", "timeout", "timed out", "connection")):
            raise
        r = client.chat.completions.create(model=model, messages=msgs, temperature=0.2)
    return _parse_json(r.choices[0].message.content)


def complete_json(system, user, retries=2):
    """Повертає dict. Результат кешується на диску.
- При 404 або денному ліміті (TPD) модель виключається до кінця запуску.
- При хвилинному ліміті (TPM/ITPM/RPM) або таймауті перемикається на іншу модель або чекає скидання ліміту."""
    global _active_pair, last_cached

    chain = _candidate_chain()
    if not chain:
        raise RuntimeError("Не задано жодного API-ключа у .env (GROQ_API_KEY / GEMINI_API_KEY / OPENROUTER_API_KEY).")

    # 1. Перевіряємо кеш для будь-якої моделі з ланцюжка
    for prov, m in chain:
        key = hashlib.sha256((m + system + user).encode()).hexdigest()
        f = CACHE / f"{key}.json"
        if f.exists():
            last_cached = True
            _record_used(prov, m)
            return json.loads(f.read_text(encoding="utf-8"))

    last_cached = False
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    last_err = None

    for round_idx in range(15):
        alive = [pair for pair in chain if pair not in _dead_models]
        if not alive:
            break

        now = time.time()
        ready = [pair for pair in alive if _cooldown_until.get(pair, 0) <= now]
        if not ready:
            next_pair = min(alive, key=lambda p: _cooldown_until.get(p, 0))
            sleep_s = max(1.0, _cooldown_until[next_pair] - now + 0.5)
            print(f"[llm] хвилинний ліміт токенів (TPM) — чекаю {sleep_s:.0f}с для {next_pair[0]}/{next_pair[1]}...")
            time.sleep(sleep_s)
            ready = [next_pair]

        if _active_pair in ready:
            idx = ready.index(_active_pair)
            ready = ready[idx:] + ready[:idx]

        for prov, model in ready:
            for attempt in range(retries):
                try:
                    data = _call_once(prov, model, msgs)
                    if _active_pair != (prov, model):
                        if _active_pair is not None:
                            print(f"[llm] переключився на {prov}/{model}")
                        _active_pair = (prov, model)
                    _record_used(prov, model)
                    key = hashlib.sha256((model + system + user).encode()).hexdigest()
                    (CACHE / f"{key}.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                    return data
                except Exception as e:
                    last_err = e
                    err = str(e)
                    low = err.lower()
                    is_429 = "429" in err or "rate_limit" in low or "too many requests" in low
                    is_404 = "404" in err or "does not exist" in low or "not found" in low or "not supported" in low

                    if is_404:
                        _dead_models.add((prov, model))
                        print(f"[llm] модель {prov}/{model} недоступна, виключаю...")
                        break

                    if is_429:
                        wait_s = _parse_retry_seconds(err)
                        if _is_daily_limit(err, wait_s):
                            _dead_models.add((prov, model))
                            print(f"[llm] денний ліміт вичерпано для {prov}/{model}, виключаю...")
                        else:
                            cd = (wait_s + 1.0) if wait_s is not None else 45.0
                            _cooldown_until[(prov, model)] = time.time() + cd
                            print(f"[llm] хвилинний ліміт для {prov}/{model} (пауза ~{cd:.0f}с), пробую іншу модель...")
                        break

                    if attempt < retries - 1:
                        time.sleep(1.5)
                    else:
                        _cooldown_until[(prov, model)] = time.time() + 10.0
                        print(f"[llm] помилка/таймаут на {prov}/{model} ({e}), пробую іншу...")
                        break

    raise RuntimeError(f"Усі доступні моделі вичерпали ліміт або повернули помилку. Остання помилка: {last_err}")


if __name__ == "__main__" and "--models" in sys.argv:
    print("\n".join(available_models(_client())))