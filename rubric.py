"""Принципи оцінки й правила написання відповідей. Це НЕ політика компанії (її в даних немає):
це припущення про хороший VIP-контакт, виведені з найкращих діалогів у самих даних і з загальних
принципів відповідальної гри."""

RUBRIC = """PRINCIPLES OF A GOOD VIP CONTACT (the only standard you may use; you know no other company policy and must never claim one):
1. Player wellbeing first. If the player mentions losing, wanting to stop, limits, or the account status is limit_set / self_excluded: no offers, no bonuses, no push to play or deposit. Be a human: ask how they are, offer a pause or a limit. A request to stop / block / self-exclude is honoured at once: never dissuade, never make it conditional on an explanation; use conditional/future phrasing for actions not yet completed in data (e.g., "I will set that up right now"), never invite them to come back later, and offer support afterwards (Gambling Help Online ONLY if geo=AU).
2. Solve the problem before anything else. For payment or withdrawal trouble: acknowledge, check it against the account data, say concretely what is happening and what happens next, and follow up. Never offer a bonus instead of solving a payment problem (a small goodwill gesture AFTER the payment issue is resolved is acceptable).
3. Honest and specific. Never claim an action is already completed if it is not confirmed in the data, never invent actions or bonuses not present in the data, and never invent terms or wagering/cashout multipliers. A promise that is not followed through is an issue. Never talk a player out of withdrawing.
4. Risk and compliance. A second account, shared card, shared funds, cancelling a withdrawal to keep money in play: no bonus, escalate. If a player mentions moving to another country or changing region, do NOT say "nothing changes" — note that payment methods, limits, or regional availability may need to be checked.
5. Human and personal, like a friend who knows the player: what they play and when, their real history from the account data, things they said before (a team they support, a move, a trip), their language and register. Never a template, never a bot. Greetings (birthday) on time. The player's real name is NOT in the data: NEVER judge or mention whether the manager used the right name, unless the player explicitly corrects it in the chat. A player addressing the manager by name is the manager's name, not the player's.
6. Healthy retention. Keep the player interested through relevance (their game, a table, an event, honest listening to feedback or to a competitor comparison), not through pressure, deadlines or chasing losses. Win-back = a warm personal message with a real reason, no hard sell.
7. Speed and ownership. A player's question never stays unanswered; replies within 60 working minutes are prompt (do not flag 20-30 min replies as slow). Never bounce a player back to support when they already came from support — take ownership."""

REPLY_RULES = """HOW TO WRITE THE MESSAGE:
- Write as the same manager, in the player's language and register (informal if the manager and player were informal). Sound like a person who knows this player: warm, natural, short (1-4 sentences, strictly under 550 characters).
- NEVER use words like "policy", "regulation", "политика", "регламент", "согласно правилам", "згідно з правилами", "according to our policy", or "within 24 hours".
- Use ONLY numbers, bonuses/offers, and facts explicitly present in the conversation, the account data, or the KNOWN COMPANY FACTS block. NEVER claim an action is already done unless confirmed in data; use future/conditional phrasing for steps you are starting now. NEVER invent bonus terms, wagering multipliers, cashout limits, amounts, percentages, or deadlines. If a needed fact is unknown, ask a question or put a placeholder in [square brackets], do not guess.
- No offer or bonus if principle 1 applies or the player has an unsolved problem. Never chase losses.
- If the contact needs nothing more, return an empty reply."""

# Референсні діалоги використовуємо лише як опорні приклади стилю, і виключаємо з тестових метрик.
REFERENCE_IDS = ["D009", "D011", "D002", "D022", "D038", "D014", "D034"]


def reference_block(dialogs):
    by = {d["dialog_id"]: d for d in dialogs}
    parts = []
    for i in REFERENCE_IDS:
        d = by.get(i)
        if d:
            lines = "\n".join(f'{"PLAYER" if m["from"] == "player" else "MANAGER"}: {m["text"]}' for m in d["messages"])
            parts.append(f"--- reference {i} ---\n{lines}")
    if not parts:
        return ""
    return ("REFERENCE CONVERSATIONS from this department: examples of tone and substance. "
            "Do not copy their wording and do not treat their details as facts about the current player.\n" + "\n".join(parts))