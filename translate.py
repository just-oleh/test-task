"""Переклад висновків LLM на льоту. Аналіз робиться ОДИН раз (базовою мовою), а коли
інтерфейс перемикають на іншу мову, перекладаємо лише короткі тексти і кешуємо результат на диску.
Цитати з переписки і саму пропоновану відповідь (вона мовою гравця) не чіпаємо."""
import json
from i18n import LANG_NAME
import llm

SYSTEM = ("Translate the string values of the JSON object into __LANG__. Keep the keys. Keep names, numbers, currency amounts "
          "and anything in «» unchanged. Natural, plain wording. Return ONLY the JSON object.")

def translate_texts(texts, lang, base):
    """Список рядків -> список рядків. Якщо мова та сама, режим mock чи помилка LLM: повертаємо оригінал."""
    if lang == base or llm.is_mock() or not any(texts):
        return list(texts)
    try:
        payload = {str(i): t for i, t in enumerate(texts) if t}
        out = llm.complete_json(SYSTEM.replace("__LANG__", LANG_NAME[lang]), json.dumps(payload, ensure_ascii=False))
        return [out.get(str(i), t) if t else t for i, t in enumerate(texts)]
    except Exception:
        return list(texts)

def translate_llm_out(o, lang, base):
    """Перекладає summary, пояснення проблем і сильних сторін, картку гравця, причину відповіді."""
    o = json.loads(json.dumps(o))
    slots = []   # (посилання на контейнер, ключ, текст)
    def add(c, k):
        if isinstance(c.get(k), str) and c[k]:
            slots.append((c, k, c[k]))
    add(o, "summary")
    for it in o.get("issues", []) + o.get("strengths", []):
        add(it, "why")
    card = o.get("player_card") or {}
    for k, v in card.items():
        if isinstance(v, str):
            add(card, k)
        elif isinstance(v, list):
            for i, s in enumerate(v):
                if isinstance(s, str) and s:
                    slots.append((v, i, s))
    if o.get("reply"):
        add(o["reply"], "why")
    new = translate_texts([s[2] for s in slots], lang, base)
    for (c, k, _), t in zip(slots, new):
        c[k] = t
    return o
