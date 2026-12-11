"""Спільні функції: текст переписки, факти про гравця і мова гравця для промптів."""
import re

def transcript(d):
    return "\n".join(f'[{m["sent_at"][5:16]}] {"PLAYER" if m["from"] == "player" else "MANAGER"}: {m["text"]}' for m in d["messages"])

def facts(p):
    return (f"brand={p.brand}, geo={p.geo}, language={p.language}, assigned manager={p.manager}, VIP since={p.vip_since}, "
            f"birthday={p.birthday}, account status={p.account_status}, "
            f"deposits 30d=${p.deposits_30d_usd} ({p.deposits_30d_count} deposits; previous 30d=${p.deposits_prev_30d_usd}, {p.deposits_prev_30d_count} deposits), "
            f"failed deposits 7d={p.failed_deposits_7d}, pending withdrawal=${p.pending_withdrawal_usd}, "
            f"bonuses 30d=${p.bonuses_30d_usd}, last login={str(p.last_login_at)[:10]}, favourite game={p.favorite_game}. "
            f"NOTE: player names are omitted from CSV for privacy, so a manager using a first name is normal — NEVER flag, mention, or penalize a player's name as unverified unless the player explicitly corrects it in the chat.")

def player_language(d, p):
    """Мова відповіді гравцеві: за його власними повідомленнями, а якщо їх немає, то з CSV.
    (Не мова інтерфейсу: гравець, який пише російською, не повинен отримувати українську.)"""
    text = " ".join(m["text"] for m in (d["messages"] if d else []) if m["from"] == "player")
    cyr = len(re.findall(r"[а-яіїєґё]", text, re.I))
    lat = len(re.findall(r"[a-z]", text, re.I))
    if cyr + lat == 0:
        return p.language
    if cyr > lat:
        return "uk" if re.search(r"[іїєґ]", text, re.I) else "ru"
    return "en"
