# Despliegue en Render (rápido)
1) Crea repo GitHub y sube el contenido de este paquete.
2) En Render, crea 2 servicios:
   - Web: start `streamlit run dashboards/picks_dashboard.py --server.port 10000`
   - Worker: start `python adapters/telegram_bot.py`
3) Añade secretos en Render: TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, EV_ALERT_THRESHOLD (opcional)
4) Push y espera build. Dashboard estará disponible y bot enviará alertas.

Notas:
- Reemplaza models/simple_model.py con tu modelo real para probabilidades más precisas.
- Asegura que tu bot token sea guardado como secret; no lo subas al repo público.
