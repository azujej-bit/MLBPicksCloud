"""Modelo pluggable.
Reemplaza predict_prob con tu modelo real (por ejemplo cargando un .pkl).
La función debe devolver una probabilidad (0..1) de que el seleccionado gane.
"""
def predict_prob(home_team, away_team):
    # Placeholder: naive probability based on team name hashing for slight variation.
    # Replace with real model loading and inference.
    s = (hash(home_team) % 100) / 100.0
    t = (hash(away_team) % 100) / 100.0
    # Give slight edge to home team
    prob = 0.5 + (s - t) * 0.1
    if prob < 0.01: prob = 0.01
    if prob > 0.99: prob = 0.99
    return round(prob, 4)
