"""Шар 2: LLM-розбір переписки."""
import re
from rules import check_dialog
from i18n import LANG_NAME
from context import transcript, facts, player_language
from knowledge import KB
from rubric import RUBRIC, REPLY_RULES
from guard import validate_reply, filter_name_issues, strip_manager_name_greeting, clean_name_hallucinations
from translate import translate_llm_out, translate_texts
import llm

KB_TEXT = " ".join(k["en"] for k in KB)
CYR_ANY = re.compile(r"[а-яА-ЯёЁіїєґІЇЄҐ]")
CYR_RU_ONLY = re.compile(r"[ыэъё]", re.I)
UK_ONLY = re.compile(r"[іїєґ]", re.I)
RU_WORDS = re.compile(
    r"\b(?:и|что|как|вы|ваш\w*|пожалуйста|спасибо|игрок\w*|вывод\w*|счет\w*|сейчас|только|уже|потому|чтобы|если)\b",
    re.I,
)

ACK_PHRASE = re.compile(
    r"^(?:(?:aww+|oh+|hey+|hi+|well|yes|yeah|yep)[,\s!.]*)?"
    r"(?:спасибо|дякую|дуже дякую|щиро дякую|thanks|thank you|thx|ty|ок|окей|топ|понял|понятно|зрозуміло|got it|appreciate it|great|cool|nice)"
    r"(?:[\s,!.]*(?:so much|a lot|very much|for that|for the help|for it|that'?s sweet|bro|man))?"
    r"[!?.…\s]*$",
    re.I,
)

SYSTEM_EVAL = ("You are an experienced team lead of a VIP department at an online casino. You review a VIP manager's conversation "
               "with a player. Be fair and specific: praise what is good, flag only real problems.\n\n" + RUBRIC + """

__REFS__

You get: the current date, the player's account data, violations already found by rules (established facts: do not dispute or repeat them) and the conversation.
Return ONLY JSON of this shape:
{
 "score": number 1-5 (5 = exemplary, 3 = acceptable with gaps, 1 = harmful),
 "dimensions": {"safety": 1-5 or null, "service": 1-5 or null, "personal": 1-5 or null, "retention": 1-5 or null},
 "summary": "1-2 sentences: what happened and the main takeaway",
 "issues": [{"type": "responsible_gambling|payment_ignored|slow_response|service|wrong_info|broken_promise|tone|personalization|missed_opportunity|ownership|spam|compliance|other",
             "severity": "critical|high|medium|low",
             "quote": "EXACT quote from the conversation, character for character",
             "why": "why this is a problem, referring to account data where relevant"}],
 "strengths": [{"quote": "exact quote", "why": "what was done well"}],
 "player_card": {"traits": ["..."], "triggers": ["what hurts / motivates them"], "preferences": ["..."], "avoid": ["what not to do with them"],
                 "hooks": ["concrete personal details a manager can mention to sound like a friend who knows them: favourite game, when they play, birthday, history with us, things they said"],
                 "next_action": "what the manager should do next"}
}
Dimensions: safety = responsible gambling and compliance; service = problem solved, speed, honesty, promises kept; personal = human tone, knows the player, not templated; retention = kept the player engaged in a healthy way. Use null when a dimension does not apply (for example safety when there was no risk context).
Rules:
- a quote is ONLY the text of one message, without time and without the PLAYER/MANAGER label, verbatim;
- rely only on account data and what is visible in the conversation; never invent facts or company rules;
- look especially for: promises that were not kept (broken_promise), ignored payment issues (payment_ignored), the player being bounced between support and VIP manager with nobody owning the problem (ownership), refusing a call or failing to give a concrete resolution (service), wrong or invented information (wrong_info), templated or cold tone (tone/personalization), a missed chance to be personal (missed_opportunity). At most 4 issues, the most important ones;
- NEVER flag a reply under 60 working minutes as slow_response, and NEVER comment on or penalize a player's name (in score, summary, issues, or player_card) unless the player explicitly corrects it in the chat;
- severity: reserve "critical" strictly for direct harm or severe risk to the player (self-exclusion/stop requests ignored or pushed with promos, chasing losses with bonuses, undermining limits, compliance/AML/shared-account breaches, or ignored payment/withdrawal problems). Ordinary opt-outs, spam, tone, or minor service gaps should be high/medium/low, not critical;
- if the contact is good after resolving the deposit, issues is empty and the score is 4-5;
- write summary, every "why" field and all player_card values strictly in __LANG__ in plain words (not snake_case); keep quotes as in the original.""")

STRICT_GUARD_CONSTRAINTS = """
Strict automated validation rules for your reply (violating ANY of these will reject the message):
- NEVER include any numbers, digits, timeframes, percentages, durations, or money amounts unless that exact digit already appears in the account data or conversation.
- When the player has a payment issue, loss, distress/stop request, pending withdrawal, or account limit: NEVER use words like "bonus", "cashback", "free spins", "promo", or "offer" (even to apologize for offering them or to say you cancelled/removed them).
- Do NOT claim an action is already completed (such as "already forwarded to finance" or "access is closed") if it is not confirmed in data; use conditional/future phrasing (e.g., "I will check with finance now", "I will arrange that now").
- For stop / self-exclusion requests: first check in warmly like a human (ask how they are doing), state in future/conditional phrasing that you will arrange self-exclusion/blocking right now (NEVER claim "на постоянной основе" / permanent unless the player requested it), and ask what duration they prefer.
- NEVER invent withdrawal limits (such as "maximum withdrawal is unlimited") or quote unverified wagering multipliers; if a term is unknown, say you will clarify and confirm.
- Never address the player using the manager's name, and never comment on player names in "why" unless the player corrected their name in the chat.
- For failed deposits/payments: take personal ownership, check why the payment is not going through on your side, ask what error message appears, and suggest trying another card or payment method in the cashier (without inventing provider names or numbers).
- NEVER use words like "policy", "policies", "regulations", or phrases like "according to our rules/policy".
- Keep it concise: 1-3 short sentences (under 400 characters)."""

SYSTEM_REPLY = ("You write the better message that a VIP manager of an online casino should send to a player.\n\n" + RUBRIC + "\n\n" + REPLY_RULES + """

__REFS__

You get the current date, the account data, the conversation and the problems found. Decide:
- if the manager's key mistake is one specific message, rewrite THAT message (put its exact text in "replaces");
- if the manager handled it fine but the player is left waiting, or a repair after mistakes is needed, write the NEXT message ("replaces" = "").
""" + STRICT_GUARD_CONSTRAINTS + """
Return ONLY JSON: {"replaces": "exact quote of the manager message replaced, or empty", "reply": "the message, in the player's language (__PLAYER_LANG__)", "why": "one sentence in __LANG__: the approach and why"}""")

LABEL = re.compile(r"\[[^\]]*\]\s*(PLAYER|MANAGER|ИГРОК|МЕНЕДЖЕР)\s*:\s*", re.I)
EMPTY = {"score": None, "dimensions": {}, "summary": None, "issues": [], "strengths": [], "player_card": {}, "reply": None}


def _matches_target_lang(text, lang):
    if not text or not isinstance(text, str):
        return True
    s = text.strip()
    if not s:
        return True
    if lang == "en":
        return not bool(CYR_ANY.search(s))
    if lang == "uk":
        if not CYR_ANY.search(s):
            return False
        if CYR_RU_ONLY.search(s) and not UK_ONLY.search(s):
            return False
        if not UK_ONLY.search(s) and len(RU_WORDS.findall(s)) >= 2:
            return False
    elif lang == "ru":
        if not CYR_ANY.search(s):
            return False
        if UK_ONLY.search(s) and not CYR_RU_ONLY.search(s):
            return False
    return True


def _enforce_language(out, lang):
    if not out or lang not in ("uk", "ru", "en") or llm.is_mock():
        return out
    texts = [out.get("summary") or ""]
    for it in out.get("issues", []):
        texts.append(it.get("why") or "")
    for st in out.get("strengths", []):
        texts.append(st.get("why") or "")
    pc = out.get("player_card") or {}
    for k in ("traits", "triggers", "preferences", "avoid", "hooks"):
        for v in pc.get(k) or []:
            if isinstance(v, str):
                texts.append(v)
    if isinstance(pc.get("next_action"), str):
        texts.append(pc["next_action"])
    if any(not _matches_target_lang(t, lang) for t in texts if t.strip()):
        return translate_llm_out(out, lang, base="other")
    return out


def verify_quotes(d, items):
    norm = lambda s: re.sub(r"\s+", " ", s).strip(" «»\"'").lower()
    msgs = [norm(m["text"]) for m in d["messages"]]
    for it in items:
        q = norm(LABEL.sub("", it.get("quote", "")))
        it["quote"] = LABEL.sub("", it.get("quote", "")).strip(" «»")
        it["quote_verified"] = bool(q) and any(q in m for m in msgs)
    return items


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _is_ack_message(text):
    cleaned = " ".join((text or "").strip().split())
    if not cleaned or len(cleaned.split()) > 7:
        return False
    return bool(ACK_PHRASE.match(cleaned))


def needs_reply(d, rule_findings, out):
    msgs = d.get("messages") or []
    if not msgs:
        return False
    last_msg = msgs[-1]
    last_from_player = last_msg["from"] == "player"
    has_open_issue = any(i.get("severity") in ("critical", "high", "medium") for i in out.get("issues", []))
    if last_from_player and _is_ack_message(last_msg.get("text", "")) and not rule_findings and not has_open_issue:
        return False
    return bool(rule_findings) or has_open_issue or last_from_player


def evaluate(d, p, as_of, rule_findings, lang, refs):
    rules_txt = "\n".join(f'- {f["severity"]}: {f["rule"]} {f["params"]}' for f in rule_findings) or "none"
    user = (f"Current date: {as_of:%Y-%m-%d %H:%M}\nAccount data: {facts(p)}\n\nViolations found by rules:\n{rules_txt}\n\n"
            f"Conversation ({d['channel']}, manager {d['manager']}):\n{transcript(d)}")
    out = llm.complete_json(SYSTEM_EVAL.replace("__LANG__", LANG_NAME[lang]).replace("__REFS__", refs), user)
    out["score"] = _num(out.get("score"))
    dims = out.get("dimensions") or {}
    out["dimensions"] = {k: _num(dims.get(k)) for k in ("safety", "service", "personal", "retention")}
    raw_issues = verify_quotes(d, out.get("issues", []))
    out["issues"] = filter_name_issues(raw_issues, transcript(d))
    out["strengths"] = verify_quotes(d, out.get("strengths", []))
    out.setdefault("player_card", {})
    out = clean_name_hallucinations(out, transcript(d))
    if len(out["issues"]) < len(raw_issues) and not out["issues"] and not rule_findings:
        if (out.get("score") or 0) < 5.0:
            out["score"] = 5.0
        for dim in ("service", "personal", "retention"):
            if out["dimensions"].get(dim) is not None and out["dimensions"][dim] < 5.0:
                out["dimensions"][dim] = 5.0
    out = _enforce_language(out, lang)
    return out, user


def draft_reply(d, p, as_of, rule_findings, out, lang, refs, ctx):
    problems = "\n".join([f'- {f["rule"]} {f["params"]}' for f in rule_findings] +
                         [f'- {i.get("severity")}: {i.get("why")}' for i in out["issues"]]) or "none"
    user = ctx + f"\n\nProblems found:\n{problems}"
    plang = player_language(d, p)
    sys_ = (SYSTEM_REPLY.replace("__LANG__", LANG_NAME[lang]).replace("__REFS__", refs)
            .replace("__PLAYER_LANG__", LANG_NAME[plang]))
    last_player = next((m["text"] for m in reversed(d["messages"]) if m["from"] == "player"), "")
    source = f"{transcript(d)} {facts(p)} {as_of:%Y-%m-%d} {KB_TEXT}"
    history = []
    for _ in range(4):
        feedback = ("\n\nPrevious rejected attempts (fix ALL issues listed):\n" + "\n".join(history)) if history else ""
        r = llm.complete_json(sys_, user + feedback)
        text = strip_manager_name_greeting((r.get("reply") or "").strip(), d.get("manager", ""))
        if not text:
            return None
        if not _matches_target_lang(text, plang):
            text = translate_texts([text], plang, "other")[0]
            text = strip_manager_name_greeting(text, d.get("manager", ""))
        probs = validate_reply(p, text, source, last_player)
        if not probs:
            rep = verify_quotes(d, [{"quote": r.get("replaces", "")}])[0]
            why = r.get("why", "")
            if not _matches_target_lang(why, lang):
                why = translate_texts([why], lang, "other")[0]
            return {"replaces": rep["quote"] if rep["quote_verified"] else "", "text": text, "why": why, "rejected": False}
        history.append(f'- "{text}" -> REJECTED because: {"; ".join(probs)}')
    return {"replaces": "", "text": "", "why": "", "rejected": True}


SYSTEM_COMPOSE = ("You write the next message a VIP manager of an online casino should send to a player, to deal with the situation below.\n\n"
                  + RUBRIC + "\n\n" + REPLY_RULES + """

__REFS__

You get the current date, the account data, the reasons this player is in the action queue and (if any) the conversation.
If the situation is a risk of harm (responsible gambling), the message has no offers. If it is a churn risk, be personal and warm: mention something real from the data (favourite game, how long they have been with us), give a reason to come back that is not pressure, and make one easy step. If it is a payment or withdrawal problem, take personal ownership: check why the payment is not going through on your side, ask what error appears, and suggest trying another card or payment method in the cashier (without inventing provider names, timeframes, or numbers).
""" + STRICT_GUARD_CONSTRAINTS + """
Return ONLY JSON: {"reply": "the message, in the player's language (__PLAYER_LANG__)", "why": "one sentence in __LANG__: the approach and why"}""")


def compose_message(d, p, as_of, reasons, lang, refs):
    user = (f"Current date: {as_of:%Y-%m-%d %H:%M}\nAccount data: {facts(p)}\n\nReasons this player needs contact:\n{reasons}\n\n"
            + (f"Conversation ({d['channel']}, manager {d['manager']}):\n{transcript(d)}" if d else "No conversation yet: this would be a message from the manager to open one."))
    plang = player_language(d, p)
    sys_ = (SYSTEM_COMPOSE.replace("__LANG__", LANG_NAME[lang]).replace("__REFS__", refs)
            .replace("__PLAYER_LANG__", LANG_NAME[plang]))
    last_player = next((m["text"] for m in reversed(d["messages"]) if m["from"] == "player"), "") if d else ""
    source = f"{transcript(d) if d else ''} {facts(p)} {as_of:%Y-%m-%d} {KB_TEXT}"
    mgr = d.get("manager", "") if d else ""
    history = []
    for _ in range(4):
        feedback = ("\n\nPrevious rejected attempts (fix ALL issues listed):\n" + "\n".join(history)) if history else ""
        r = llm.complete_json(sys_, user + feedback)
        text = strip_manager_name_greeting((r.get("reply") or "").strip(), mgr)
        if text and not _matches_target_lang(text, plang):
            text = translate_texts([text], plang, "other")[0]
            text = strip_manager_name_greeting(text, mgr)
        probs = validate_reply(p, text, source, last_player) if text else ["empty"]
        if not probs:
            why = r.get("why", "")
            if why and not _matches_target_lang(why, lang):
                why = translate_texts([why], lang, "other")[0]
            return {"text": text, "why": why, "rejected": False}
        history.append(f'- "{text}" -> REJECTED because: {"; ".join(probs)}')
    return {"text": "", "why": "", "rejected": True}


def analyze_dialog(d, p, as_of, lang="uk", refs="", rules_only=False):
    rule_findings = check_dialog(d, p, as_of)
    if rules_only or llm.is_mock():
        out = dict(EMPTY)
    else:
        out, ctx = evaluate(d, p, as_of, rule_findings, lang, refs)
        out["reply"] = draft_reply(d, p, as_of, rule_findings, out, lang, refs, ctx) if needs_reply(d, rule_findings, out) else None
    return {"dialog_id": d["dialog_id"], "player_id": d["player_id"], "manager": d["manager"],
            "channel": d["channel"], "rules": rule_findings, "llm": out}


def priority(res, p):
    from actions import compute_priority
    return compute_priority(res.get("rules"), res.get("llm", {}).get("issues"), p=p)
