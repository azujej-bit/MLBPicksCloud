"""Conector a MLB Stats API (statsapi.mlb.com).
Funciones mínimas para schedule y boxscore/feed.
"""
import requests, datetime

BASE = 'https://statsapi.mlb.com/api/v1'

def get_todays_schedule(date=None):
    if date is None:
        date = datetime.date.today().isoformat()
    url = f"{BASE}/schedule?sportId=1&date={date}&hydrate=team,probablePitcher,person"
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()

def get_game_feed(gamePk):
    url = f"{BASE}/game/{gamePk}/feed/live"
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()
