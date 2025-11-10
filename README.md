# MLBPicks - Realtime Automatic (Cloud-ready) - José Azuaje

Generado: 2025-11-09T21:24:37.176571 UTC

Este paquete está preparado para desplegar en la nube (Render) y correr **en tiempo real**.
Características principales:
- Conectores a **MLB Stats API** y **ESPN scoreboard** para datos reales.
- Pipeline automático que actualiza `data/current_picks.json` cada 1 minuto.
- Bot de Telegram que envía alertas automáticas cuando detecta picks con EV >= 0.05.
- Dashboard Streamlit móvil-friendly (PWA) para visualizar picks en vivo.
- Archivos de despliegue: `render.yaml`, `Procfile`, `web/Dockerfile`.
- Seguridad: usa variables de entorno (TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, EV_ALERT_THRESHOLD).

IMPORTANTE: Añade tu token de Telegram como secret `TELEGRAM_TOKEN` en Render o crea `telegram_config.json` localmente.
