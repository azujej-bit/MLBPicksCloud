"""Pipeline de ingesta automático.
Genera data/current_picks.json con probabilidades del modelo y EV calculado.
"""
import os, json, datetime
from adapters import mlb_stats_api, espn_scoreboard
from models.simple_model import predict_prob

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
os.makedirs(DATA_DIR, exist_ok=True)
OUT_FILE = os.path.join(DATA_DIR, 'current_picks.json')

def implied_prob_from_odds(odds):
    try:
        odds = float(odds)
    except Exception:
        return 0.5
    if odds <= 1:
        return 1.0
    return 1.0 / odds

def compute_ev(model_prob, odds):
    imp = implied_prob_from_odds(odds)
    return model_prob * (odds - 1) - (1 - model_prob)

def extract_odds_from_espn(event):
    # ESPN odds parsing placeholder; returns decimal odds if found else None
    try:
        comps = event.get('competitions', [])
        for comp in comps:
            if comp.get('odds'):
                # complex structure; attempt best-effort
                bks = comp.get('odds', {}).get('bookmakers') or []
                if bks:
                    markets = bks[0].get('markets') or []
                    if markets:
                        outcomes = markets[0].get('outcomes') or []
                        if outcomes and len(outcomes) >= 2:
                            price = outcomes[0].get('price') or None
                            if price:
                                try:
                                    p = float(price)
                                    return p
                                except:
                                    pass
    except Exception:
        pass
    return None

def build_picks():
    today = datetime.date.today().isoformat()
    try:
        schedule = mlb_stats_api.get_todays_schedule(today)
    except Exception as e:
        print('Error fetching MLB schedule:', e)
        schedule = {}
    try:
        scoreboard = espn_scoreboard.get_scoreboard()
    except Exception as e:
        print('Warning: ESPN scoreboard not available:', e)
        scoreboard = {}

    games = []
    dates = schedule.get('dates', [])
    for d in dates:
        for game in d.get('games', []):
            home = game['teams']['home']['team']['name']
            away = game['teams']['away']['team']['name']
            gamePk = game.get('gamePk')
            # default neutral odds
            odds = 1.90
            # try to get odds from ESPN scoreboard
            for ev in scoreboard.get('events', []):
                names = [c.get('team', {}).get('displayName') for c in ev.get('competitions', [{}])[0].get('competitors', [])]
                if home in names and away in names:
                    o = extract_odds_from_espn(ev)
                    if o:
                        odds = o
            model_p = predict_prob(home, away)
            ev_value = compute_ev(model_p, odds)
            pick = {'home': home, 'away': away, 'gamePk': gamePk, 'odds': odds, 'model_p': model_p, 'ev': round(ev_value,4)}
            games.append(pick)
    payload = {'date': today, 'generated_at': datetime.datetime.utcnow().isoformat(), 'picks': games}
    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return payload

if __name__ == '__main__':
    print('Building picks (single run)')
    out = build_picks()
    print('Wrote', OUT_FILE)
