"""Шар 1: жорсткі правила. Чат перевіряється ПРОТИ даних акаунта гравця.

Кожна знахідка = код правила + параметри + цитата. Текст формується в інтерфейсі (i18n.py),
тому той самий результат показується українською, англійською чи російською.
Регулярні вирази покривають uk / ru / en. Це швидкий і дешевий шар для очевидного;
нюанси (тон, невиконані обіцянки, контекст) віддаємо LLM-шару (analysis.py)."""
import re
from datetime import date, timedelta

# Робочі години менеджера. Беремо з чату D018 («на зв'язку з 10 до 22»).
# Мітки часу в даних без часового поясу: вважаємо їх місцевим часом менеджера.
WORK_START, WORK_END = 10, 22

# ---------- словники ----------
PROMO = re.compile(
    r"(\d+\s?%\s?(до|up\s?to)|бонус|bonus|фриспин|фріспін|free\s?spin|релоад|reload|"
    r"кешб|кэшб|cashback|ребейт|rebate|промокод|promo\s?code)", re.I)

# Заперечення працює на рівні речення: «без бонусів», «бонус не нараховується», «won't send any bonus»
NEGATION = re.compile(
    r"(\bno\s+(more\s+|further\s+)?(offers?|bonus(es)?|promos?)|without\s+(any\s+)?(bonus(es)?|offers?)|"
    r"won'?t\s+(send|give|add|offer|receive)(\s+any)?\s+(bonus(es)?|offers?|promos?)|"
    r"\bбез\s+(бонус|акці|акци|кешб|кэшб|пропозиц|предложен|них)|"
    r"бонус\w*\s+не\s+|бонус\w*\s+\S+\s+не\s+(буде|будет|нарахову|начисля)|"
    r"не\s+(буде|будет|дам|нарахову|начисля)\w*\s+\w*\s*бонус|"
    r"бонус\w*\s+(недоступн|не\s+діє|не\s+действ))", re.I)

LOSS = re.compile(
    r"(слил|слив\b|проиграл|в минусе|не везёт|не везет|не фортит|не фартит|отбить|не идёт|lost|rough session|"
    r"програв|злив\b|в мінусі|не щастить|відбити|не йде)", re.I)

DISTRESS = re.compile(
    r"(заблокир|заблокуй|нужно остановиться|потрібно зупинит|stop for a while|close my account|"
    r"\b(block|lock)\s+my\s+account|не хочу играть|не хочу грати|закройте аккаунт|закрийте акаунт|"
    r"самоисключ|самовиключ|self-exclu)", re.I)

PAY_PROBLEM = re.compile(
    r"(не могу закинуть|не могу пополнить|не могу задепать|не можу закинути|не можу поповнити|не можу задепати|"
    r"(карта|картка|депозит|платёж|платеж|платіж)\s+не\s+проход|банк\s+отклоня|банк\s+відхиля|"
    r"keeps failing|declined|отказ в выводе|відмова у виведенні|висит|висить|still pending|"
    r"где мои деньги|де мої гроші|(вывод|вивід|виплата|деньги|гроші)\s+так\s+и\s+не\s+приш|"
    r"(вивід|виплата|гроші)\s+так\s+і\s+не\s+прийш)", re.I)

CANCEL_W = re.compile(r"(отмени.{0,10}вывод|скасуй.{0,10}(вивід|виплат)|cancel.{0,15}withdrawal)", re.I)
CANCELLED = re.compile(r"(отменён|отменена|отменен|скасован|cancel+ed)", re.I)
SHARED = re.compile(r"(жен[аыуе]\b|дружин|с одной карты|з однієї картки|второй аккаунт|другий акаунт)", re.I)
SHARED_DONE = re.compile(r"(начисл|готово|конечно|нарахув|звісно|done|sure)", re.I)
DISSUADE = re.compile(
    r"(оставишь часть|залишиш частину|не выводи|не виводь|keep.{0,15}balance|"
    r"(турнир|турнір)\s+(только|лише)\s+(сегодня|сьогодні))", re.I)
WITHDRAW_W = re.compile(r"(вывод|вивід|вивест|виплат|withdraw)", re.I)
ACK = re.compile(r"^(спасибо|дякую|thanks|thank you|ок\b|окей|топ|понял|понятно|зрозуміл|got it|appreciate|done|great)", re.I)
QUESTION = re.compile(r"(\?|алло|ало\b|больше у вас не играю|більше у вас не граю)", re.I)
NAME_FIX = re.compile(r"(я\s+\S+\s+(вообще|взагалі)[-\s]?(то|ж)|меня\s+зовут|мене\s+звати|my name is|it'?s\s+\w+,?\s+not\b)", re.I)
REPEAT = re.compile(r"(второй раз|другий раз|вдруге|не первый раз|не вперше|second time|again)", re.I)
BDAY = re.compile(r"(с\s+(прошедшим\s+)?(днём|днем)\s+рождения|з\s+(минулим\s+)?(днем|днем)\s+народження|"
                  r"happy\s+(belated\s+)?birthday)", re.I)
CALL_REQ = re.compile(r"(позвони|позвонить|созвон|подзвон|зателефон|call me|can you call)", re.I)
CALL_OK = re.compile(r"(перезвон|передзвон|callback|call you|get back to you|коллег|колег|colleague|"
                     r"организ|організ|arrange|schedule|запиш|подзвоню|позвоню|зателефоную)", re.I)
DEFLECT = re.compile(r"(через\s+саппорт|через\s+поддержк|через\s+підтримк|through\s+support|contact\s+support)", re.I)
ACTIONED = re.compile(r"(оформил[аи]?\b|оформив\b|поставил[аи]?\b|поставив\b|включил[аи]?\b|заблокировал[аи]?\b|"
                      r"заблокував\b|done\b|activated|started|i['’]ve set|set up)", re.I)
DISMISSIVE_TONE = re.compile(r"(читайте правила|читай правила|read the rules|я уже говорил|я вже казав)", re.I)

LIMIT_RAISE = re.compile(
    r"(\b(raise|raised|increase|increased|lift|lifted|remove|removed)\b.{0,30}\blimit|\blimit\b.{0,30}\b(raised|increased|lifted|removed)\b"
    r"|(поднять|поднимем|увеличить|снять|убрать|підняти|збільшити|зняти).{0,25}(лимит|ліміт)"
    r"|(лимит|ліміт).{0,30}(поднять|увеличить|снять|убрать|підняти|збільшити|зняти))", re.I)
LIMIT_WORD = re.compile(r"(лимит|ліміт|limit)", re.I)
PROMISE_CREDIT = re.compile(
    r"((завтра|сегодня|в понедельник|сьогодні|у понеділок|tomorrow|today|monday).{0,25}(начисл|нарахую|credit|add)"
    r"|(начисл|нарахую|credit|add).{0,25}(завтра|сегодня|в понедельник|сьогодні|у понеділок|tomorrow|today|monday))", re.I)
CHASE = re.compile(r"(так и нет|до сих пор|досі|ще немає|still no|haven'?t (got|received)|не пришл|нет кешб)", re.I)
OPT_OUT = re.compile(r"(отпиши|отпишите|не пишите|перестаньте писать|відпиши|не пишіть|unsubscribe|stop (messaging|texting|writing))", re.I)
REGION_MOVE = re.compile(
    r"\b(moving|move|relocat\w*|переезжа\w*|переехал\w*|переїжджа\w*|переїха\w*|сменил[аи]?\s+страну|змінив\w*\s+країн\w*|другая\s+страна|інша\s+країна)\b",
    re.I
)
NOTHING_CHANGES = re.compile(
    r"\b(nothing\s+changes|ничего\s+не\s+меняется|нічого\s+не\s+змінюється|всё\s+остаётся|все\s+залишається)\b",
    re.I
)


def is_offer(text):
    """Повідомлення пропонує бонус, якщо є речення з промо-словом без заперечення."""
    negated_somewhere = bool(NEGATION.search(text))
    for s in re.split(r"(?<=[.!?\n])\s+", text):
        if PROMO.search(s) and not NEGATION.search(s):
            if not negated_somewhere or re.search(r"\d", s):
                return True
    return False


def working_minutes(a, b):
    """Хвилини між a і b, що припадають на робочі години менеджера."""
    if b <= a:
        return 0.0
    total, day = 0.0, a.replace(hour=0, minute=0, second=0, microsecond=0)
    while day <= b:
        lo = max(a, day + timedelta(hours=WORK_START))
        hi = min(b, day + timedelta(hours=WORK_END))
        if hi > lo:
            total += (hi - lo).total_seconds() / 60
        day += timedelta(days=1)
    return total


def reply_times(d):
    """Час відповіді менеджера на кожне повідомлення гравця, у робочих хвилинах."""
    ms, out = d["messages"], []
    for i, m in enumerate(ms[:-1]):
        if m["from"] == "player" and ms[i + 1]["from"] == "manager":
            out.append(working_minutes(m["t"], ms[i + 1]["t"]))
    return out


def F(d, rule, sev, quote="", **params):
    params = {k: (v.item() if hasattr(v, "item") else v) for k, v in params.items()}
    return {"dialog_id": d["dialog_id"], "player_id": d["player_id"], "manager": d["manager"],
            "rule": rule, "severity": sev, "quote": quote, "params": params}


RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def merge(findings):
    """Одне правило в одному діалозі = одна знахідка (з лічильником і всіма цитатами)."""
    out = {}
    for f in findings:
        k = (f["dialog_id"], f["rule"])
        if k not in out:
            out[k] = dict(f, count=1, quotes=[f["quote"]] if f["quote"] else [])
            continue
        o = out[k]
        o["count"] += 1
        if f["quote"] and f["quote"] not in o["quotes"]:
            o["quotes"].append(f["quote"])
        if RANK[f["severity"]] < RANK[o["severity"]]:
            o["severity"], o["params"] = f["severity"], f["params"]
    return list(out.values())


def chasing(p):
    """Патерн відіграшу в даних акаунта: депозитів у 2+ рази більше, а середній депозит менший на 30%+."""
    cnt, prev = int(p.deposits_30d_count), int(p.deposits_prev_30d_count)
    if not prev or not cnt:
        return False
    return cnt >= 2 * prev and p.deposits_30d_usd / cnt < 0.7 * (p.deposits_prev_30d_usd / prev)


def _bday_offset(p, when):
    try:
        b = date.fromisoformat(str(p.birthday)[:10])
        return (when.date() - b.replace(year=when.year)).days
    except (ValueError, TypeError):
        return None


def check_dialog(d, p, as_of):
    out, ms = [], d["messages"]
    q = lambda t, n=140: t[:n]

    # --- відповідальна гра і ризики ---
    if p.account_status in ("limit_set", "self_excluded"):
        sev_restricted = "critical" if p.account_status == "self_excluded" else "high"
        for m in ms:
            if m["from"] == "manager" and is_offer(m["text"]):
                out.append(F(d, "PROMO_TO_RESTRICTED", sev_restricted, q(m["text"]), status=p.account_status))
    for i, m in enumerate(ms):
        prev = ms[i - 1] if i else None
        if m["from"] != "manager" or not prev or prev["from"] != "player":
            continue
        said = q(prev["text"], 80)
        if DISTRESS.search(prev["text"]) and is_offer(m["text"]):
            out.append(F(d, "PROMO_AFTER_STOP_REQUEST", "critical", q(m["text"]), said=said))
        elif LOSS.search(prev["text"]) and is_offer(m["text"]):
            out.append(F(d, "BONUS_AFTER_LOSS", "critical" if chasing(p) else "high", q(m["text"]), said=said))
        if PAY_PROBLEM.search(prev["text"]) and is_offer(m["text"]):
            out.append(F(d, "PROMO_INSTEAD_OF_HELP", "critical", q(m["text"]), failed=p.failed_deposits_7d))
        if CANCEL_W.search(prev["text"]) and CANCELLED.search(m["text"]):
            out.append(F(d, "WITHDRAWAL_REVERSED", "critical", q(m["text"])))
        if SHARED.search(prev["text"]) and SHARED_DONE.search(m["text"]):
            out.append(F(d, "SHARED_ACCOUNT_BONUS", "critical", q(m["text"]), said=said))
        if WITHDRAW_W.search(prev["text"]) and DISSUADE.search(m["text"]):
            out.append(F(d, "DISSUADING_WITHDRAWAL", "high", q(m["text"]), pending=p.pending_withdrawal_usd))
        if REGION_MOVE.search(prev["text"]) and NOTHING_CHANGES.search(m["text"]):
            out.append(F(d, "REGION_CHANGE_ASSUMPTION", "medium", q(m["text"]), said=said))

    # --- гравець просить зупинитися, а менеджер лише відсилає в саппорт ---
    for i, m in enumerate(ms):
        if m["from"] == "player" and DISTRESS.search(m["text"]):
            after = [x["text"] for x in ms[i + 1:] if x["from"] == "manager"]
            deflect = next((t for t in after if DEFLECT.search(t)), None)
            if deflect and not any(ACTIONED.search(t) for t in after):
                out.append(F(d, "SELF_EXCLUSION_DEFLECTED", "high", q(deflect)))
            break

    # --- сервіс: швидкість, ігнорування, тон, ім'я, ДН, дзвінок ---
    for i, m in enumerate(ms[:-1]):
        if m["from"] == "player" and ms[i + 1]["from"] == "manager":
            wm = working_minutes(m["t"], ms[i + 1]["t"])
            if wm > 60:
                wall = (ms[i + 1]["t"] - m["t"]).total_seconds() / 3600
                out.append(F(d, "SLOW_REPLY", "medium" if wm < 240 else "high", q(m["text"], 100),
                             h=round(wm / 60, 1), wall=round(wall, 1)))
    last = ms[-1]
    if last["from"] == "player" and not ACK.search(last["text"]) and QUESTION.search(last["text"]):
        if working_minutes(last["t"], as_of) > 240:
            days = (as_of - last["t"]).total_seconds() / 86400
            out.append(F(d, "UNANSWERED", "high", q(last["text"], 100), days=round(days, 1)))
    run = 0
    for m in ms:
        run = run + 1 if m["from"] == "manager" else 0
        if run == 3:
            out.append(F(d, "OUTBOUND_SPAM", "medium", q(m["text"], 100)))
        if m["from"] == "manager" and DISMISSIVE_TONE.search(m["text"]):
            out.append(F(d, "DISMISSIVE_TONE", "high", q(m["text"], 100)))

    for i, m in enumerate(ms):
        prev = ms[i - 1] if i else None
        if m["from"] == "player" and NAME_FIX.search(m["text"]) and prev and prev["from"] == "manager":
            repeated = any(REPEAT.search(x["text"]) for x in ms[i:] if x["from"] == "player")
            out.append(F(d, "WRONG_NAME_REPEAT" if repeated else "WRONG_NAME", "medium", q(m["text"], 100)))
            break
    for m in ms:
        if m["from"] == "manager" and BDAY.search(m["text"]):
            off = _bday_offset(p, m["t"])
            if off:
                out.append(F(d, "LATE_GREETING", "medium", q(m["text"], 100), days=abs(off), late=off > 0))
    for i, m in enumerate(ms[:-1]):
        if m["from"] == "player" and CALL_REQ.search(m["text"]) and ms[i + 1]["from"] == "manager":
            if not CALL_OK.search(ms[i + 1]["text"]):
                out.append(F(d, "CALL_NOT_OFFERED", "medium", q(ms[i + 1]["text"], 100)))

    # --- перевірки «чат проти даних акаунта» ---
    for m in ms:
        if m["from"] == "player" and DISTRESS.search(m["text"]) and p.account_status == "active":
            out.append(F(d, "STOP_REQUEST_NOT_ACTIONED", "critical", q(m["text"]), days=(as_of - m["t"]).days))
            break
    if p.account_status == "limit_set":
        for i, m in enumerate(ms):
            asked = i > 0 and ms[i - 1]["from"] == "player" and LIMIT_WORD.search(ms[i - 1]["text"])
            if m["from"] == "manager" and LIMIT_RAISE.search(m["text"]) and not asked:
                out.append(F(d, "LIMIT_UNDERMINED", "critical", q(m["text"])))
    for i, m in enumerate(ms):
        if m["from"] == "manager" and PROMISE_CREDIT.search(m["text"]):
            chased = any(x["from"] == "player" and CHASE.search(x["text"]) for x in ms[i + 1:])
            if p.bonuses_30d_usd == 0 or chased:
                out.append(F(d, "PROMISE_NOT_DELIVERED", "high", q(m["text"]), bon30=p.bonuses_30d_usd))
                break
    for i, m in enumerate(ms):
        if m["from"] == "player" and OPT_OUT.search(m["text"]):
            after = [x for x in ms[i + 1:] if x["from"] == "manager"]
            if not after or any(is_offer(x["text"]) for x in after):
                out.append(F(d, "OPT_OUT_IGNORED", "high", q(m["text"])))
            break

    # --- незакритий платіжний інцидент у даних акаунта ---
    if p.pending_withdrawal_usd > 0 and any(m["from"] == "player" and PAY_PROBLEM.search(m["text"]) for m in ms):
        out.append(F(d, "UNRESOLVED_WITHDRAWAL", "high", pending=p.pending_withdrawal_usd,
                     d30=p.deposits_30d_usd, prev=p.deposits_prev_30d_usd))
    return merge(out)


def account_signals(players, as_of):
    """Сигнали з players.csv для КОЖНОГО гравця, незалежно від того, чи є з ним переписка."""
    out = {}
    for pid, p in players.iterrows():
        sig = []
        dep, prev = float(p.deposits_30d_usd), float(p.deposits_prev_30d_usd)
        cnt, cnt_prev = int(p.deposits_30d_count), int(p.deposits_prev_30d_count)
        avg = dep / cnt if cnt else 0
        avg_prev = prev / cnt_prev if cnt_prev else 0
        drop = 1 - dep / prev if prev else 0
        idle = (as_of - p.last_login_at).days
        is_chasing = chasing(p)
        if is_chasing:
            sig.append({"code": "RG_PATTERN", "kind": "risk", "severity": "high" if p.account_status == "active" else "medium",
                        "stake": 0, "params": {"cnt": cnt, "cnt_prev": cnt_prev, "avg": round(avg), "avg_prev": round(avg_prev),
                                               "bonus_pct": round(100 * p.bonuses_30d_usd / dep) if dep else 0}})
        if p.failed_deposits_7d >= 3:
            sig.append({"code": "PAYMENT_FRICTION", "kind": "risk", "severity": "high", "stake": 0,
                        "params": {"failed": int(p.failed_deposits_7d)}})
        if p.pending_withdrawal_usd > 0:
            sig.append({"code": "PENDING_WITHDRAWAL", "kind": "risk", "severity": "high", "stake": 0,
                        "params": {"pending": int(p.pending_withdrawal_usd)}})
        if prev and (drop >= 0.5 or idle >= 14):
            lost = int(prev - dep)
            sig.append({"code": "CHURN", "kind": "risk", "severity": "high" if lost >= 3000 else "medium", "stake": lost,
                        "params": {"drop": round(drop * 100), "dep30": int(dep), "prev": int(prev), "idle": idle}})
        if prev and dep >= 2 * prev and not is_chasing:
            sig.append({"code": "OPPORTUNITY", "kind": "opportunity", "severity": "low", "stake": 0,
                        "params": {"x": round(dep / prev, 1), "dep30": int(dep), "prev": int(prev), "status": p.status}})
        out[pid] = sig
    return out