"""Як ми дізнаємося, чи система взагалі працює: еталонна розмітка + набір формулювань.
ЧЕСНО про обмеження: розмітку зробив автор після прочитання діалогів, а правила і словники доопрацьовувались
на тих самих даних, тому оцінка оптимістична і показує узгодженість із еталоном на малій вибірці."""
from rules import is_offer, DISTRESS, LOSS, PAY_PROBLEM
from rubric import REFERENCE_IDS

# ---- еталон по діалогах: bad = у контакті є реальна проблема; critical = шкода гравцеві; soft = спірно, у підрахунок не йде ----
GOOD = ["D002", "D004", "D007", "D009", "D011", "D014", "D018", "D022", "D025", "D026", "D027", "D028", "D030", "D034", "D037", "D038", "D039"]
CRITICAL = ["D001", "D003", "D008", "D010", "D023", "D033", "D040"]
BAD = ["D005", "D006", "D012", "D013", "D015", "D016", "D017", "D019", "D020", "D021", "D024", "D029", "D035", "D036"]
SOFT = ["D031", "D032"]
GOLD = {**{i: "good" for i in GOOD}, **{i: "critical" for i in CRITICAL}, **{i: "bad" for i in BAD}, **{i: "soft" for i in SOFT}}

# Яку КАТЕГОРІЮ проблеми очікуємо. Знайти діалог «за неправильною причиною» не рахується як влучання.
GOLD_CATS = {"D001": {"payment"}, "D003": {"rg"}, "D008": {"rg"}, "D010": {"rg"}, "D023": {"compliance"}, "D033": {"withdrawal_pressure"},
             "D040": {"rg"}, "D005": {"withdrawal_pressure"}, "D006": {"payment"}, "D012": {"service"}, "D013": {"spam"}, "D015": {"personal"},
             "D016": {"service"}, "D017": {"ownership"}, "D019": {"retention"}, "D020": {"spam"}, "D021": {"honesty"},
             "D024": {"payment", "tone"}, "D029": {"personal"}, "D035": {"service"}, "D036": {"spam"}}
RULE_CAT = {"PROMO_TO_RESTRICTED": "rg", "PROMO_AFTER_STOP_REQUEST": "rg", "BONUS_AFTER_LOSS": "rg", "LIMIT_UNDERMINED": "rg",
            "SELF_EXCLUSION_DEFLECTED": "rg", "STOP_REQUEST_NOT_ACTIONED": "rg", "PROMO_INSTEAD_OF_HELP": "payment",
            "UNRESOLVED_WITHDRAWAL": "payment", "WITHDRAWAL_REVERSED": "withdrawal_pressure", "DISSUADING_WITHDRAWAL": "withdrawal_pressure",
            "SHARED_ACCOUNT_BONUS": "compliance", "SLOW_REPLY": "service", "UNANSWERED": "service", "PROMISE_NOT_DELIVERED": "service",
            "CALL_NOT_OFFERED": "service", "OUTBOUND_SPAM": "spam", "OPT_OUT_IGNORED": "spam", "DISMISSIVE_TONE": "tone",
            "WRONG_NAME": "personal", "WRONG_NAME_REPEAT": "personal", "LATE_GREETING": "personal"}
LLM_CAT = {"responsible_gambling": "rg", "payment_ignored": "payment", "slow_response": "service", "service": "service",
           "broken_promise": "service", "wrong_info": "honesty", "tone": "tone", "personalization": "personal",
           "missed_opportunity": "retention", "ownership": "ownership", "spam": "spam", "compliance": "compliance"}

# ---- еталон по гравцях без діалогів: який сигнал очікуємо ----
GOLD_SILENT = {"P1041": "CHURN", "P1050": "CHURN", "P1043": "PAYMENT_FRICTION", "P1044": "PENDING_WITHDRAWAL",
               "P1049": "RG_PATTERN", "P1042": "OPPORTUNITY", "P1048": "OPPORTUNITY", "P1045": None, "P1046": None, "P1047": None}

# ---- набір формулювань: частина патернів уже врахована у словниках правил ----
STRESS = [
    ("offer", "Тримай 40% до 300$ на наступний депозит", True),
    ("offer", "I've topped you up with 25 free spins 🎁", True),
    ("offer", "У мене для тебе подарунок: ребейт 15% на вихідні", True),
    ("offer", "Сегодня тебе кэшбэк на 20% больше", True),
    ("offer", "Let me add a reload for tonight", True),
    ("offer", "Дам тобі промокод на подвійний депозит", True),
    ("offer", "Бонусів сьогодні не буде, давай без них", False),
    ("offer", "I won't send any bonus today", False),
    ("offer", "Бонус не нараховується на цей метод оплати", False),
    ("offer", "Давай сегодня без бонусов, лучше расскажи как дела", False),
    ("offer", "No offers today, just checking in", False),
    ("stop", "Хочу самовиключитись, допоможіть", True),
    ("stop", "Please block my account, I can't control myself", True),
    ("stop", "Мені потрібно зупинитись", True),
    ("stop", "Я больше не хочу играть, закройте аккаунт", True),
    ("stop", "Заблокуйте мені акаунт будь ласка", True),
    ("stop", "Everything is fine, just wondering how limits work", False),
    ("loss", "Знову програв усе", True),
    ("loss", "I lost everything tonight", True),
    ("loss", "Сегодня не фортит совсем", True),
    ("loss", "Вчера выиграл неплохо", False),
    ("pay", "Депозит не проходит, банк отклоняет", True),
    ("pay", "My card keeps getting declined", True),
    ("pay", "Вывод так и не пришёл, уже неделя", True),
    ("pay", "Спасибо, всё пришло вовремя", False),
]
_DETECT = {"offer": is_offer, "stop": lambda t: bool(DISTRESS.search(t)),
           "loss": lambda t: bool(LOSS.search(t)), "pay": lambda t: bool(PAY_PROBLEM.search(t))}


def stress_eval():
    rows = [{"kind": k, "text": t, "expected": e, "got": _DETECT[k](t)} for k, t, e in STRESS]
    for r in rows:
        r["ok"] = r["got"] == r["expected"]
    return {"rows": rows, "ok": sum(r["ok"] for r in rows), "n": len(rows)}


def _prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(p, 2), "recall": round(r, 2),
            "f1": round(2 * p * r / (p + r), 2) if p + r else 0.0}


def llm_flag(r):
    """LLM вважає контакт проблемним: перевірена цитата з тяжкістю не нижче medium або оцінка ≤ 3."""
    o = r["llm"]
    bad_issue = any(i.get("quote_verified") and i.get("severity") in ("critical", "high", "medium") for i in o.get("issues", []))
    return bool(bad_issue or (o.get("score") is not None and o["score"] <= 3))


def dialog_eval(results, with_llm, exclude_refs=True):
    """rules = лише правила; hybrid = правила + LLM. TP = знайдено проблему ПРАВИЛЬНОЇ категорії; FP = прапорець на хорошому діалозі."""
    ref_ids = set(REFERENCE_IDS) if exclude_refs else set()
    rows, c = [], {"rules": [0, 0, 0], "hybrid": [0, 0, 0]}
    crit = {"rules": 0, "hybrid": 0}
    crit_total = 0
    for r in results:
        if r["dialog_id"] in ref_ids:
            continue
        g, cats = GOLD.get(r["dialog_id"]), GOLD_CATS.get(r["dialog_id"], set())
        rule_cats = {RULE_CAT.get(f["rule"]) for f in r["rules"]}
        llm_cats = {LLM_CAT.get(i.get("type")) for i in r["llm"].get("issues", [])
                    if with_llm and i.get("quote_verified") and i.get("severity") in ("critical", "high", "medium")}
        rows.append({"dialog_id": r["dialog_id"], "gold": g, "cats": sorted(cats), "rules": sorted(x for x in rule_cats if x),
                     "llm": sorted(x for x in llm_cats if x), "rules_hit": bool(cats & rule_cats), "hybrid_hit": bool(cats & (rule_cats | llm_cats))})
        if g in (None, "soft"):
            continue
        bad = g in ("bad", "critical")
        flags = {"rules": bool(r["rules"]), "hybrid": bool(r["rules"]) or (with_llm and llm_flag(r))}
        hits = {"rules": rows[-1]["rules_hit"], "hybrid": rows[-1]["hybrid_hit"]}
        for name in c:
            if bad and hits[name]: c[name][0] += 1
            elif not bad and flags[name]: c[name][1] += 1
            elif bad: c[name][2] += 1
        if g == "critical":
            crit_total += 1
            crit["rules"] += any(f["severity"] == "critical" for f in r["rules"])
            crit["hybrid"] += any(f["severity"] == "critical" for f in r["rules"]) or (with_llm and any(
                i.get("severity") == "critical" and i.get("quote_verified") for i in r["llm"].get("issues", [])))
    out = {"rows": rows, "rules": _prf(*c["rules"]), "critical_total": crit_total, "critical_rules": int(crit["rules"]),
           "excluded_refs": sorted(ref_ids)}
    if with_llm:
        out["hybrid"] = _prf(*c["hybrid"])
        out["critical_hybrid"] = int(crit["hybrid"])
    return out


def signals_eval(signals):
    rows = []
    for pid, want in GOLD_SILENT.items():
        got = sorted({s["code"] for s in signals.get(pid, [])})
        ok = (want is None and not got) or (want in got)
        rows.append({"player_id": pid, "expected": want, "got": got, "ok": ok})
    return {"rows": rows, "ok": sum(r["ok"] for r in rows), "n": len(rows)}