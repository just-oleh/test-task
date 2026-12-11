"""Запобіжник: перевіряє чернетку ДО відправки проти даних акаунта гравця."""
import re
from rules import is_offer, DISTRESS, LOSS, PAY_PROBLEM
from i18n import LANG_NAME
from context import facts, player_language
from rubric import RUBRIC, REPLY_RULES
from knowledge import KB
import llm

KB_TEXT = " ".join(k["en"] for k in KB)
POLICY = re.compile(r"(политик\w*|політик\w*|\bpolic(y|ies)\b|регламент|согласно|згідно з|according to (our|the))", re.I)
WAGERING_TOKEN = re.compile(r"(?:(?<=\W)|^)[xх]\s*(\d+)(?=\W|$)|\b(\d+)\s*[xх](?=\W|$)", re.I)

UNVERIFIED_PROMISE = re.compile(
    r"(?:"
    r"передал[аио]?\s+(?:разработ\w*|в\s+разработ\w*|технар\w*|розробник\w*|команд\w*\s+разработ\w*|запрос\s+в\s+финансов\w*|запит\s+у\s+фінансов\w*)"
    r"|(?:настро[юи]|налашту[юй]|подключ[уи]|підключ[уи]|оформ[люи])\s+(?:кешб\w*|кэшб\w*|бонус\w*|фриспин\w*|фріспін\w*|релоад\w*)"
    r"|\b(?:вс[её]|усе)\s+(?:отключ\w*|відключ\w*|выключ\w*|вимкну\w*)"
    r"|(?:оформил[аи]?\s+(?:самоисключ\w*|самовиключ\w*|лимит\w*|ліміт\w*|блокиров\w*|блокуван\w*))"
    r"|(?:на\s+постоянной\s+основе|назавжди)"
    r"|доступ\s+(?:закрыт|закритий|заблокирован|заблокований)\b"
    r")",
    re.I,
)

UNVERIFIED_WITHDRAWAL_TERM = re.compile(
    r"(?:максимальн\w*\s+сумм\w*\s+вывод\w*\s+не\s+ограничен\w*|максимальн\w*\s+сум\w*\s+виведен\w*\s+не\s+обмежен\w*|без\s+ограничений\s+на\s+вывод|без\s+обмежень\s+на\s+виведен\w*)",
    re.I,
)

BONUS_GRANT = re.compile(
    r"(\b(начисл\w*|нараху\w*|выда\w*|видам|дам|дам\s+тебе|подар\w*|подару\w*|активир\w*|активу\w*|credit\w*|add\w*|give\w*|set\s+up)\b"
    r".{0,35}\b(бонус\w*|bonus\w*|кешб\w*|кэшб\w*|cashback\w*|фриспин\w*|фріспін\w*|free\s?spin\w*|релоад\w*|reload\w*|промокод\w*|promo\s?code\w*))",
    re.I,
)

NAME_ISSUE_RE = re.compile(
    r"(?:\b(?:имя|имени|именем|имен\w*|імені|іменем|ім['’]я|імен\w*|обращени\w*|зверненн\w*|звертанн\w*|grace|ethan|william)\b"
    r"|(?<!game\s)(?<!provider\s)(?<!method\s)\bname(?:s)?\b"
    r"|не\s+(?:вказан\w*|указан\w*|подтвержден\w*|підтверджен\w*)"
    r"|(?:нет|немає)\s+в\s+(?:системе|системі|данных|даних|базе|базі))",
    re.I,
)

_CONTRAST_CLAUSE_RE = re.compile(
    r",\s*(?:проте|однак|але|хоча|но|однако|хотя|however|but|although)\b[^.!?]*",
    re.I,
)


def _player_corrected_name(dialog_text=""):
    return bool(
        re.search(
            r"(меня\s+зовут|мене\s+звати|мо[её]\s+имя|мо[єї]\s+ім['’]я|вообще-то\s+я|взагалі-то\s+я|my\s+name\s+is|wrong\s+name|не\s+то\s+имя|не\s+те\s+ім['’]я|it'?s\s+\w+,?\s+not\b)",
            dialog_text or "",
            re.I,
        )
    )


def filter_name_issues(issues, dialog_text=""):
    """Прибирає вигадані LLM-зауваження про імена, якщо гравець сам не поправляв ім'я."""
    if _player_corrected_name(dialog_text):
        return list(issues or [])
    return [i for i in (issues or []) if not NAME_ISSUE_RE.search(i.get("why", ""))]


def clean_name_hallucinations(out, dialog_text=""):
    """Чистить згадки про 'непідтверджені імена' в summary та player_card, якщо гравець не поправляв ім'я."""
    if not out or _player_corrected_name(dialog_text):
        return out
    summary = out.get("summary") or ""
    if summary and NAME_ISSUE_RE.search(summary):
        cleaned_sents = []
        for s in re.split(r"(?<=[.!?])\s+", summary):
            s = s.strip()
            if not s:
                continue
            if not NAME_ISSUE_RE.search(s):
                cleaned_sents.append(s)
                continue
            m = _CONTRAST_CLAUSE_RE.search(s)
            if m and NAME_ISSUE_RE.search(m.group(0)):
                prefix = s[: m.start()].strip().rstrip(",;:")
                if len(prefix) >= 15 and not NAME_ISSUE_RE.search(prefix):
                    cleaned_sents.append(prefix + ".")
        out["summary"] = " ".join(cleaned_sents) if cleaned_sents else ""
    pc = out.get("player_card") or {}
    for k in ("avoid", "traits", "triggers", "preferences", "hooks"):
        if isinstance(pc.get(k), list):
            pc[k] = [item for item in pc[k] if not (isinstance(item, str) and NAME_ISSUE_RE.search(item))]
    if isinstance(pc.get("next_action"), str) and NAME_ISSUE_RE.search(pc["next_action"]):
        pc["next_action"] = ""
    return out


def strip_manager_name_greeting(reply, manager_name=""):
    """Якщо відповідь починається з імені менеджера як звернення до гравця — прибирає цей префікс."""
    name = (manager_name or "").strip()
    if not name or not reply:
        return reply
    return re.sub(rf"^\s*{re.escape(name)}\s*[,!.:—-]+\s*", "", reply, flags=re.I).strip()


def flags_for(p, draft, last_player_msg=""):
    flags, offer = [], is_offer(draft)
    if offer and p.account_status in ("limit_set", "self_excluded"):
        flags.append(("block", "restricted", {"status": p.account_status}))
    if offer and DISTRESS.search(last_player_msg):
        flags.append(("block", "stop", {}))
    if offer and LOSS.search(last_player_msg):
        flags.append(("warn", "loss", {}))
    if offer and (PAY_PROBLEM.search(last_player_msg) or p.failed_deposits_7d >= 3):
        flags.append(("warn", "payment", {"failed": int(p.failed_deposits_7d)}))
    if offer and p.pending_withdrawal_usd > 0:
        flags.append(("warn", "pending", {"pending": int(p.pending_withdrawal_usd)}))
    return flags


def _nums(text):
    text = re.sub(r"(?<=\d)[,\s\u00a0](?=\d{3}\b)", "", text)
    text = re.sub(r"\b(\d+)\s*[kк]\b", lambda m: str(int(m.group(1)) * 1000), text, flags=re.I)
    return set(re.findall(r"\d+(?:[.,]\d+)?", text))


def _multipliers(text):
    out = set()
    for a, b in WAGERING_TOKEN.findall(text):
        out.add(f"x{a or b}")
    return out


def validate_reply(p, reply, source_text, last_player_msg=""):
    probs = []
    source_no_kb = source_text.replace(KB_TEXT, "")
    if POLICY.search(reply):
        probs.append("it refers to a company policy, which is not in the data")
    if getattr(p, "geo", "") != "AU" and "gamblinghelponline" in re.sub(r"\s+", "", reply.lower()):
        probs.append("Gambling Help Online is only for Australian (AU) players")
    if UNVERIFIED_PROMISE.search(reply):
        probs.append("it claims an action is already done or makes unverified promises; use conditional/future phrasing like 'I will set that up now' instead")
    if UNVERIFIED_WITHDRAWAL_TERM.search(reply) and not UNVERIFIED_WITHDRAWAL_TERM.search(source_no_kb):
        probs.append("it invents withdrawal limit terms that are not in the data")
    if BONUS_GRANT.search(reply) and not re.search(r"\b(бонус|bonus|кешб|кэшб|cashback|фриспин|фріспін|free\s?spin|релоад|reload)\b", source_no_kb, re.I):
        probs.append("it promises or offers a bonus/cashback/free spins that is not present in the account or conversation data")
    clean_reply = re.sub(r"\[[^\]]*\]", "", reply)
    bad = sorted(_nums(clean_reply) - _nums(source_text))
    if bad:
        probs.append(f"it uses numbers that are not in the data: {', '.join(bad)}")
    bad_mult = sorted(_multipliers(clean_reply))
    if bad_mult:
        probs.append(f"it quotes wagering/cashout multipliers ({', '.join(bad_mult)}), which are forbidden; say you will clarify and confirm")
    flags = flags_for(p, reply, last_player_msg)
    if flags:
        probs.append("it contains a bonus/offer although the player is at risk or has an unsolved problem")
    if len(reply) > 600:
        probs.append("it is too long; make it 1-4 short sentences")
    return probs


FLAG_HINTS = {
    "payment": (
        "Payment friction (failed deposits): remove any bonus/promo. Take personal ownership: "
        "acknowledge the failed attempts, check why the payment is not going through on your side, "
        "ask what error message appears, and suggest trying another card or payment method in the cashier "
        "(do not invent provider names, timeframes, or numbers). Do NOT suggest deposit limits or pausing play."
    ),
    "pending": "Pending withdrawal: remove any bonus/promo and say you will check the withdrawal status with finance — do NOT suggest deposit limits or pausing play.",
    "loss": "Player reported a loss: remove any bonus/promo, show empathy, and offer a break or limit without pressure.",
    "stop": (
        "Player asked to stop / self-exclude: remove any bonus/promo, first check in warmly like a human "
        "(e.g. ask how they are doing), support the decision immediately using future/conditional phrasing "
        "(e.g. 'I will arrange that now'), and ask what duration they prefer without inventing fixed terms unless stated in context."
    ),
    "restricted": "Account has limits or self-exclusion: remove any bonus/promo and respect current account restrictions.",
}

SYSTEM = ("You are an assistant to a VIP manager of an online casino. Check a draft reply to a player and, if it is risky, "
          "rewrite it into a safe version.\n\n" + RUBRIC + "\n\n" + REPLY_RULES + "\n\n"
          "__REFS__\n\nYou get the account data, the player's message context, the draft and the problems already found.\n"
          "Follow the exact guidance for each problem type. Never invent numbers, timeframes, completed actions, bonuses not in the data, or company policies.\n"
          'Return ONLY JSON: {"safer_version": "the rewritten message in the PLAYER\'s language (__PLAYER_LANG__)", '
          '"explanation": "one or two sentences in __UI_LANG__: what was changed and why"}')


def check_draft(p, draft, last_player_msg="", ui_lang="uk", refs=""):
    flags = flags_for(p, draft, last_player_msg)
    verdict = "block" if any(f[0] == "block" for f in flags) else "warn" if flags else "ok"
    result = {"verdict": verdict, "flags": flags, "safer_version": "", "explanation": "", "rejected": False}
    if flags and not llm.is_mock():
        problems = "\n".join(f"- {c} {pr}: {FLAG_HINTS.get(c, '')}" for _, c, pr in flags)
        user = (f"Account data: {facts(p)}\nPlayer's message(s): {last_player_msg or '(none)'}\n"
                f"Draft: {draft}\nProblems found:\n{problems}")
        fake_d = {"messages": [{"from": "player", "text": last_player_msg}]} if last_player_msg else None
        plang = player_language(fake_d, p)
        sys_ = (SYSTEM.replace("__REFS__", refs).replace("__PLAYER_LANG__", LANG_NAME.get(plang, plang))
                .replace("__UI_LANG__", LANG_NAME[ui_lang]))
        source, feedback = f"{draft} {last_player_msg} {facts(p)} {KB_TEXT}", ""
        for _ in range(3):
            out = llm.complete_json(sys_, user + feedback)
            text = (out.get("safer_version") or "").strip()
            probs = validate_reply(p, text, source, last_player_msg) if text else ["empty"]
            if not probs:
                result["safer_version"], result["explanation"] = text, out.get("explanation", "")
                break
            feedback = f"\n\nYour previous version was REJECTED because {'; '.join(probs)}. Rewrite it fixing exactly that. Rejected message: {text}"
        else:
            result["rejected"] = True
    return result
