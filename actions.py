"""Черга дій: що менеджеру зробити далі, по кожному гравцеві. Об'єднує три джерела:
знахідки правил у переписці, перевірені LLM-проблеми і сигнали з players.csv (вони є і в гравців без переписки)."""

WEIGHT = {"critical": 10, "high": 5, "medium": 2, "low": 1}

# код знахідки -> код дії (None = це оцінка минулого, а не крок на сьогодні)
RULE_ACTION = {
    "PROMO_TO_RESTRICTED": "rg", "PROMO_AFTER_STOP_REQUEST": "rg", "BONUS_AFTER_LOSS": "rg", "LIMIT_UNDERMINED": "rg",
    "SELF_EXCLUSION_DEFLECTED": "stop", "STOP_REQUEST_NOT_ACTIONED": "stop",
    "PROMO_INSTEAD_OF_HELP": "payment", "UNRESOLVED_WITHDRAWAL": "withdrawal",
    "WITHDRAWAL_REVERSED": "withdrawal_pressure", "DISSUADING_WITHDRAWAL": "withdrawal_pressure",
    "SHARED_ACCOUNT_BONUS": "compliance", "UNANSWERED": "reply", "PROMISE_NOT_DELIVERED": "promise",
    "OPT_OUT_IGNORED": "optout", "OUTBOUND_SPAM": "stop_spam", "CALL_NOT_OFFERED": "personal",
    "REGION_CHANGE_ASSUMPTION": "personal",
    "SLOW_REPLY": None, "LATE_GREETING": None, "WRONG_NAME": None, "WRONG_NAME_REPEAT": None,
}
SIG_ACTION = {"RG_PATTERN": "rg_check", "PAYMENT_FRICTION": "payment", "PENDING_WITHDRAWAL": "withdrawal",
              "CHURN": "winback", "OPPORTUNITY": "opportunity"}
RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def compute_priority(rules_list=None, llm_issues=None, signals_list=None, p=None):
    """Єдина формула пріоритету для діалогів і черги дій."""
    rules_list = rules_list or []
    llm_issues = llm_issues or []
    signals_list = signals_list or []

    score = sum(WEIGHT.get(f.get("severity", "low"), 1) for f in rules_list)
    score += sum(WEIGHT.get(s.get("severity", "low"), 1) for s in signals_list)

    llm_weights = []
    for i in llm_issues:
        # У результатах аналізу перевіряємо quote_verified; у сформованих reasons — src == "llm"
        is_verified_llm = i.get("quote_verified", True) if "quote_verified" in i else (i.get("src") == "llm")
        if is_verified_llm:
            llm_weights.append(WEIGHT.get(i.get("severity", "low"), 1))
    score += sum(sorted(llm_weights, reverse=True)[:2])

    stake = max([0] + [s.get("stake", 0) for s in signals_list])
    if stake:
        score += min(stake / 1000, 10)
    elif p is not None and getattr(p, "deposits_prev_30d_usd", 0):
        drop = max(0.0, 1.0 - float(p.deposits_30d_usd) / float(p.deposits_prev_30d_usd))
        score += drop * 10

    return round(float(score), 1)


def build_actions(results, players, signals):
    """Повертає список гравців у порядку пріоритету. Кожен: reasons (чому) і actions (що зробити)."""
    by_player = {r["player_id"]: r for r in results}
    queue = []
    for pid, p in players.iterrows():
        r = by_player.get(pid)
        reasons, acts = [], {}
        player_signals = signals.get(pid, [])
        if r:
            for f in r["rules"]:
                reasons.append({"src": "rule", "code": f["rule"], "severity": f["severity"], "params": f["params"],
                                "quotes": f.get("quotes", []), "count": f.get("count", 1)})
                a = RULE_ACTION.get(f["rule"])
                if a and (a not in acts or RANK[f["severity"]] < RANK[acts[a]]):
                    acts[a] = f["severity"]
            for i in r["llm"].get("issues", []):
                if i.get("quote_verified") and i.get("severity") in ("critical", "high"):
                    reasons.append({"src": "llm", "severity": i["severity"], "text": i.get("why", ""), "quotes": [i.get("quote", "")]})
        stake = 0
        for s in player_signals:
            reasons.append({"src": "signal", "code": s["code"], "severity": s["severity"], "params": s["params"], "kind": s["kind"]})
            a = SIG_ACTION[s["code"]]
            if a not in acts or RANK[s["severity"]] < RANK[acts[a]]:
                acts[a] = s["severity"]
            stake = max(stake, s["stake"])
        # у чергу потрапляє той, кому є що робити: є дія або сигнал
        if not acts:
            continue
        score = compute_priority(
            rules_list=r["rules"] if r else [],
            llm_issues=[x for x in reasons if x["src"] == "llm"],
            signals_list=player_signals,
            p=p,
        )
        queue.append({"player_id": pid, "manager": p.manager, "dialog_id": r["dialog_id"] if r else None,
                      "priority": score, "stake": int(stake), "reasons": reasons,
                      "actions": sorted(acts, key=lambda a: RANK[acts[a]]),
                      "top": min((x["severity"] for x in reasons), key=RANK.get),
                      "opportunity_only": all(x.get("kind") == "opportunity" for x in reasons)})
    return sorted(queue, key=lambda q: -q["priority"])