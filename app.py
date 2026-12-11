"""Запуск: streamlit run app.py"""
import json
from pathlib import Path
import pandas as pd
import streamlit as st
import llm
import quality as Q
from actions import build_actions
from analysis import analyze_dialog, compose_message, priority
from data import load
from guard import check_draft
from i18n import LANGS, S, tr
from knowledge import KB, CONFLICTS, kb_block
from rubric import reference_block
from rules import account_signals, reply_times, WORK_START, WORK_END
from translate import translate_llm_out, translate_texts

st.set_page_config(page_title="Chat QC", layout="wide")

# ---- шапка: назва ліворуч, вибір мови праворуч ----
head_l, head_r = st.columns([7, 1.4])
with head_r:
    lang = st.selectbox("lang", list(LANGS), format_func=LANGS.get, key="lang", label_visibility="collapsed")
t = lambda k, **kw: tr(lang, k, **kw)
esc = lambda s: str(s).replace("$", "\\$")
ICON = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "⚪"}
with head_l:
    st.title(t("title"))

dialogs, players, as_of = load()
by_id = {d["dialog_id"]: d for d in dialogs}
refs = reference_block(dialogs) + "\n\n" + kb_block()
signals = account_signals(players, as_of)


@st.cache_data(show_spinner=False)
def load_results(mtime):
    f = Path("results.json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    rs = []
    for d in dialogs:
        r = analyze_dialog(d, players.loc[d["player_id"]], as_of, rules_only=True)
        r["priority"] = priority(r, players.loc[d["player_id"]])
        rs.append(r)
    return {"as_of": str(as_of.date()), "lang": "uk", "mock": True, "results": rs, "signals": signals, "missing": True}


@st.cache_data(show_spinner=False)
def cached_summaries(raw_summaries, target_lang, source_lang, is_mock_mode):
    if target_lang == source_lang or is_mock_mode or llm.is_mock():
        return list(raw_summaries)
    return translate_texts(list(raw_summaries), target_lang, source_lang)


_res_file = Path("results.json")
res = load_results(_res_file.stat().st_mtime if _res_file.exists() else None)
base = res["lang"]
if res.get("missing"):
    st.warning(t("no_results"))
elif res.get("mock"):
    st.warning(t("mock"))
if lang != base and (res.get("mock") or llm.is_mock()):
    st.caption(t("untranslated_lang", base=base))
queue = build_actions(res["results"], players, signals)


def tx(o):
    """Висновки LLM мовою інтерфейсу: аналіз зроблено один раз, переклад береться з кешу."""
    if lang == base or res.get("mock") or llm.is_mock():
        return o
    with st.spinner(t("translating")):
        return translate_llm_out(o, lang, base)


def reason_text(x):
    if x["src"] == "llm":
        return x["text"], ""
    key = ("sig." if x["src"] == "signal" else "rule.") + x["code"]
    fkey = "facts." + x["code"]
    return tr(lang, key, **x["params"]), (tr(lang, fkey, **x["params"]) if fkey in S else "")


def act_title(code):
    return t("act." + code).split(":")[0]


def show_chat(d):
    for m in d["messages"]:
        who = t("who_player") if m["from"] == "player" else t("who_manager")
        st.markdown(f'**{who}** · {m["sent_at"][5:16]}  \n{esc(m["text"])}')


tabs = st.tabs([t(k) for k in ("tab_actions", "tab_dialogs", "tab_guard", "tab_mgr", "tab_quality", "tab_how")])

# ================= 1. ЧЕРГА ДІЙ =================
with tabs[0]:
    st.write(t("act_intro"))
    mgrs = st.multiselect(t("filter_mgr"), sorted(players.manager.unique()))
    rows_q = [q for q in queue if not mgrs or q["manager"] in mgrs]
    st.dataframe(pd.DataFrame([{
        t("col_priority"): q["priority"], t("col_player"): q["player_id"], t("col_manager"): q["manager"],
        t("col_stake"): q["stake"] or None,
        t("col_actions"): " · ".join(act_title(a) for a in q["actions"][:3])} for q in rows_q]),
        width="stretch", hide_index=True)
    if rows_q:
        pid = st.selectbox(t("col_player"), [q["player_id"] for q in rows_q],
                           format_func=lambda x: f"{x} · {players.loc[x].manager}")
        q = next(x for x in rows_q if x["player_id"] == pid)
        p, d = players.loc[pid], by_id.get(q["dialog_id"])
        st.write(esc(f'**{pid}** · {p.brand} · {p.geo} · {t("p_status")}: {p.account_status}'))
        st.caption(esc(t("p_dep", a=p.deposits_30d_usd, b=p.deposits_prev_30d_usd, g=p.favorite_game, bd=p.birthday)))
        c1, c2 = st.columns(2)
        with c1:
            st.subheader(t("why_title"))
            for x in q["reasons"]:
                why, facts = reason_text(x)
                icon = "🟢" if x.get("kind") == "opportunity" else ICON[x["severity"]]
                n = f" {t('times', n=x['count'])}" if x.get("count", 1) > 1 else ""
                st.markdown(esc(f"{icon} **{why}**{n}" + (f"  \n{facts}" if facts else "")))
                for qt in x.get("quotes", []):
                    st.caption(esc(f"«{qt}»"))
        with c2:
            st.subheader(t("do_title"))
            for a in q["actions"]:
                title, _, detail = t("act." + a).partition(":")
                st.markdown(esc(f"**{title}:**{detail}"))
            if st.button(t("gen_btn"), key=f"gen_{pid}"):
                if llm.is_mock():
                    st.info(t("llm_needed"))
                else:
                    reasons_txt = "\n".join("- " + " ".join(reason_text(x)).strip() for x in q["reasons"])
                    with st.spinner("…"):
                        out = compose_message(d, p, as_of, reasons_txt, lang, refs)
                    if out["rejected"] and d:
                        saved = next((r["llm"].get("reply") for r in res["results"] if r["dialog_id"] == d["dialog_id"]), None)
                        if saved and not saved.get("rejected") and saved.get("text"):
                            out = {"text": saved["text"], "why": saved.get("why", ""), "rejected": False}
                    if out["rejected"]:
                        st.error(t("draft_rejected"))
                    else:
                        st.success(esc(f"**{t('draft_title')}**  \n{out['text']}"))
                        if out["why"]:
                            st.caption(esc(out["why"]))
        if d:
            with st.expander(f"{t('open_chat')} · {d['dialog_id']}"):
                show_chat(d)
        else:
            st.caption(t("no_chat"))

# ================= 2. ПЕРЕПИСКИ =================
with tabs[1]:
    rs = res["results"]
    summaries = cached_summaries(
        tuple(r["llm"].get("summary") or "" for r in rs),
        lang,
        base,
        bool(res.get("mock")),
    )
    rows = []
    for r, sm in zip(rs, summaries):
        sev = [f["severity"] for f in r["rules"]]
        rows.append({t("col_dialog"): r["dialog_id"], t("col_player"): r["player_id"], t("col_manager"): r["manager"],
                     t("col_priority"): r["priority"], t("col_critical"): sev.count("critical"), t("col_high"): sev.count("high"),
                     t("col_score"): r["llm"].get("score"), t("col_summary"): sm})
    df = pd.DataFrame(rows).sort_values(t("col_priority"), ascending=False)
    st.dataframe(df, width="stretch", hide_index=True)
    pick = st.selectbox(t("open_dialog"), df[t("col_dialog")].tolist())
    r = next(x for x in rs if x["dialog_id"] == pick)
    d, p = by_id[pick], players.loc[by_id[pick]["player_id"]]
    out = tx(r["llm"])
    c1, c2 = st.columns(2)
    with c1:
        st.subheader(t("chat"))
        show_chat(d)
    with c2:
        st.subheader(t("found"))
        dims = [(k, v) for k, v in (out.get("dimensions") or {}).items() if v is not None]
        if dims:
            st.caption(" · ".join(f"{t('dim_' + k)} {v:g}" for k, v in dims))
        for f in r["rules"]:
            why, facts = reason_text({"src": "rule", "code": f["rule"], **f})
            n = f" {t('times', n=f['count'])}" if f.get("count", 1) > 1 else ""
            st.markdown(esc(f'{ICON[f["severity"]]} **{why}**{n}  \n_{f["rule"]}_ {("· " + facts) if facts else ""}'))
            for qt in f.get("quotes", []):
                st.caption(esc(f"«{qt}»"))
        if res.get("mock"):
            st.caption(t("mock_summary"))
        for i in out.get("issues", []):
            badge = t("quote_ok") if i.get("quote_verified") else t("quote_bad")
            st.markdown(esc(f'{ICON.get(i.get("severity", "low"), "⚪")} **{i.get("why", "")}**  \n«{i.get("quote", "")}» ({badge})'))
        for s in out.get("strengths", []):
            st.markdown(esc(f'🟢 {s.get("why", "")}  \n«{s.get("quote", "")}»'))
        rep = out.get("reply")
        if rep and rep.get("rejected"):
            st.warning(t("reply_rejected"))
        elif rep and rep.get("text"):
            head = t("better_reply") if rep.get("replaces") else t("next_msg")
            sub = (f"  \n_{t('replaces', q=rep['replaces'])}_" if rep.get("replaces") else "")
            st.info(esc(f"**{head}**{sub}  \n{rep['text']}" + (f"  \n\n_{t('reply_why')}: {rep['why']}_" if rep.get("why") else "")))
        if not r["rules"] and not out.get("issues") and not res.get("mock"):
            st.success(t("clean"))
    st.caption(t("account_data") + ": " + ", ".join(f"{k}={v}" for k, v in p[["account_status", "failed_deposits_7d", "pending_withdrawal_usd", "deposits_30d_usd", "deposits_prev_30d_usd"]].items()))
    card = out.get("player_card")
    if card:
        with st.expander(t("card_title")):
            for k in ("traits", "triggers", "preferences", "hooks", "avoid", "next_action"):
                v = card.get(k)
                if v:
                    st.write(esc(f"**{t('card_' + k)}:** " + (", ".join(v) if isinstance(v, list) else v)))

# ================= 3. ПЕРЕВІРКА ЧЕРНЕТКИ =================
with tabs[2]:
    st.write(t("guard_intro"))
    pid = st.selectbox(t("guard_player"), players.index.tolist(), key="gp")
    last = ""
    if pid in {d["player_id"] for d in dialogs}:
        d0 = next(d for d in dialogs if d["player_id"] == pid)
        pm = [m["text"] for m in d0["messages"] if m["from"] == "player"]
        last = " | ".join(pm[-3:]) if pm else ""
    last = st.text_area(t("guard_last"), last, key=f"last_{pid}")
    draft = st.text_area(t("guard_draft"), t("guard_default"), key=f"draft_{lang}")
    if st.button(t("guard_btn")):
        out = check_draft(players.loc[pid], draft, last, lang, refs)
        {"ok": st.success, "warn": st.warning, "block": st.error}[out["verdict"]](t("verdict_" + out["verdict"]))
        for _, code, params in out["flags"]:
            st.write("•", esc(tr(lang, f"guard.{code}", **params)))
        if out["safer_version"]:
            st.info(esc(f"**{t('safer')}**  \n" + out["safer_version"] + ("  \n_" + out["explanation"] + "_" if out["explanation"] else "")))
        elif out["rejected"]:
            st.warning(t("draft_rejected"))

# ================= 4. МЕНЕДЖЕРИ =================
with tabs[3]:
    st.write(t("mgr_intro", a=WORK_START, b=WORK_END))
    agg = {}
    for r in res["results"]:
        a = agg.setdefault(r["manager"], {"n": 0, "crit": 0, "high": 0, "rt": [], "sc": [], "pr": 0.0})
        a["n"] += 1
        a["crit"] += sum(f["severity"] == "critical" for f in r["rules"])
        a["high"] += sum(f["severity"] == "high" for f in r["rules"])
        a["rt"] += reply_times(by_id[r["dialog_id"]])
        if r["llm"].get("score") is not None:
            a["sc"].append(r["llm"]["score"])
        a["pr"] += r["priority"]
    cols = tr(lang, "mgr_cols")
    st.dataframe(pd.DataFrame([[m, a["n"], a["crit"], a["high"], round(sum(a["rt"]) / len(a["rt"])) if a["rt"] else None,
                                round(sum(a["sc"]) / len(a["sc"]), 1) if a["sc"] else None,
                                round(a["pr"] / a["n"], 1) if a["n"] else 0.0]
                               for m, a in agg.items()], columns=cols).sort_values(cols[-1], ascending=False),
                 width="stretch", hide_index=True)
    st.caption(t("mgr_avg_note"))

# ================= 5. ЯКІСТЬ СИСТЕМИ =================
with tabs[4]:
    st.info(t("q_intro"))
    with_llm = not res.get("mock")
    ev = Q.dialog_eval(res["results"], with_llm, exclude_refs=True)
    st.subheader(t("q_dialogs"))
    mrows = [[t("q_rules"), ev["rules"]["precision"], ev["rules"]["recall"], ev["rules"]["f1"], f'{ev["critical_rules"]}/{ev["critical_total"]}']]
    if with_llm:
        mrows.append([t("q_hybrid"), ev["hybrid"]["precision"], ev["hybrid"]["recall"], ev["hybrid"]["f1"], f'{ev["critical_hybrid"]}/{ev["critical_total"]}'])
    else:
        st.caption(t("q_no_llm"))
    st.dataframe(pd.DataFrame(mrows, columns=tr(lang, "q_metrics")), width="stretch", hide_index=True)
    if ev.get("excluded_refs"):
        st.caption(t("q_refs_excluded", refs=", ".join(ev["excluded_refs"])))
    miss = [r for r in ev["rows"] if r["gold"] in ("bad", "critical") and not r["rules_hit"]]
    if miss:
        st.markdown(f"**{t('q_misses')}**")
        st.dataframe(pd.DataFrame([[r["dialog_id"], ", ".join(r["cats"]), ", ".join(r["rules"]) or "-", ", ".join(r["llm"]) or "-"] for r in miss],
                                  columns=tr(lang, "q_misses_cols")), width="stretch", hide_index=True)
        st.caption(t("q_misses_note"))
    sg = Q.signals_eval(signals)
    st.subheader(f'{t("q_signals")}: {sg["ok"]}/{sg["n"]}')
    st.dataframe(pd.DataFrame([[r["player_id"], r["expected"] or "-", ", ".join(r["got"]) or "-", "✅" if r["ok"] else "❌"] for r in sg["rows"]],
                              columns=tr(lang, "q_signals_cols")), width="stretch", hide_index=True)
    sx = Q.stress_eval()
    st.subheader(f'{t("q_stress")}: {sx["ok"]}/{sx["n"]}')
    yn = lambda b: t("q_yes") if b else t("q_no")
    st.dataframe(pd.DataFrame([[r["kind"], r["text"], yn(r["expected"]), yn(r["got"]), "✅" if r["ok"] else "❌"] for r in sx["rows"]],
                              columns=tr(lang, "q_stress_cols")), width="stretch", hide_index=True)
    st.caption(t("q_stress_note"))

# ================= 6. ЯК ЦЕ ПРАЦЮЄ =================
with tabs[5]:
    st.markdown(t("how"))
    st.subheader(t("kb_title"))
    st.caption(t("kb_note"))
    for k in KB:
        st.markdown(esc(f"- {k[lang]} _({k['src']})_"))
    st.markdown(f"**{t('kb_conflicts')}**")
    for c in CONFLICTS:
        st.markdown(esc(f"- {c[lang]}"))