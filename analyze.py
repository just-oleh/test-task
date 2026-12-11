"""Запуск: python analyze.py [--lang uk] [--rules-only]
Пише results.json (його читає веб-сторінка). --rules-only: без LLM, лише таблиця правил у консолі."""
import argparse, json, os, time, collections
from datetime import datetime, timezone

ap = argparse.ArgumentParser()
ap.add_argument("--lang", default="uk", choices=["uk", "en", "ru"],
                help="мова LLM-розбору (інші мови інтерфейс перекладає на льоту і кешує)")
ap.add_argument("--rules-only", action="store_true", help="без LLM: показати знахідки правил")
args = ap.parse_args()
if args.rules_only:
    os.environ["LLM_PROVIDER"] = "mock"

from data import load
from analysis import analyze_dialog, priority, EMPTY
from rules import account_signals, check_dialog
from rubric import reference_block
from knowledge import kb_block
import llm

llm.reset_session_state()
dialogs, players, as_of = load()
refs = reference_block(dialogs) + "\n\n" + kb_block()   # еталонні діалоги + база фактів для промптів
print(f"Провайдер: {llm.provider()}, модель: {llm.model_name()}, mock={llm.is_mock()}")

results = []
for i, d in enumerate(dialogs, 1):
    p = players.loc[d["player_id"]]
    try:
        r = analyze_dialog(d, p, as_of, args.lang, refs)
    except Exception as e:
        print(f"  {d['dialog_id']}: помилка LLM ({e}); лишаю тільки правила")
        r = {"dialog_id": d["dialog_id"], "player_id": d["player_id"], "manager": d["manager"], "channel": d["channel"],
             "rules": check_dialog(d, p, as_of), "llm": dict(EMPTY)}
    r["priority"] = priority(r, p)
    results.append(r)
    print(f"{i}/{len(dialogs)} {d['dialog_id']} [{llm.model_name()}] priority={r['priority']}")
    if not llm.is_mock() and not llm.last_cached:
        time.sleep(2.0)   # пауза лише коли був реальний запит в API, а не з кешу

used = llm.used_models()
if not used and not llm.is_mock():
    used = [f"{llm.provider()}/{llm.model_name()}"]

payload = {
    "as_of": str(as_of.date()),
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "provider": llm.provider(),
    "models": used,
    "lang": args.lang,
    "mock": llm.is_mock(),
    "results": results,
    "signals": account_signals(players, as_of),
}

with open("results.json", "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)
print("Готово: results.json")

if args.rules_only:
    sev = collections.Counter(f["severity"] for r in results for f in r["rules"])
    print("\nЗнахідок:", sum(sev.values()), dict(sev))
    for r in sorted(results, key=lambda r: -r["priority"]):
        for f in r["rules"]:
            print(f'{f["severity"]:8} {r["dialog_id"]} {r["manager"]:7} {f["rule"]:26} ×{f["count"]}')