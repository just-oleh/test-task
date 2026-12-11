"""Завантаження даних: переписки та картки гравців."""
import json
from datetime import datetime
import pandas as pd

def load(dialogs_path="data/dialogs.json", players_path="data/players.csv"):
    raw = json.load(open(dialogs_path, encoding="utf-8"))
    as_of = datetime.fromisoformat(raw["as_of"] + "T23:59:00")
    dialogs = raw["dialogs"]
    for d in dialogs:
        for m in d["messages"]:
            m["t"] = datetime.fromisoformat(m["sent_at"])
    players = pd.read_csv(players_path, parse_dates=["last_deposit_at", "last_withdrawal_at", "last_login_at"])
    return dialogs, players.set_index("player_id"), as_of
