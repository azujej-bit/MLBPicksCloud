"""Conector simple a ESPN scoreboard JSON.
Nota: ESPN endpoints no son oficiales; la estructura puede cambiar.
"""
import requests, datetime

ESPN_BASE = 'https://site.api.espn.com/apis/site/v2/sports/baseball/mlb/scoreboard'

def get_scoreboard(date=None):
    if date is None:
        date = datetime.date.today().strftime('%Y%m%d')
    params = {'dates': date}
    r = requests.get(ESPN_BASE, params=params, timeout=10)
    r.raise_for_status()
    return r.json()
