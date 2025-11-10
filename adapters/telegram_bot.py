"""Telegram bot autonomous runner for MLBPicks.
Reads TELEGRAM_TOKEN and TELEGRAM_CHAT_ID from environment or telegram_config.json.
Runs scheduler to refresh picks every minute and sends alerts for EV >= EV_ALERT_THRESHOLD.
"""
import os, json, logging, time
from apscheduler.schedulers.background import BackgroundScheduler

CONFIG_FILE = 'telegram_config.json'
DATA_FILE = os.path.join('data','current_picks.json')
EV_ALERT_THRESHOLD = float(os.getenv('EV_ALERT_THRESHOLD', '0.05'))  # default threshold

def load_config():
    token = os.getenv('TELEGRAM_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID') or os.getenv('TELEGRAM_CHAT')
    if token and chat_id:
        return {'token': token, 'chat_id': chat_id}
    if not os.path.exists(CONFIG_FILE):
        print(f'No existe {CONFIG_FILE}. Copia telegram_config.json.example a {CONFIG_FILE} y configura token/chat_id.')
        return None
    with open(CONFIG_FILE,'r',encoding='utf-8') as f:
        return json.load(f)

def load_picks():
    if not os.path.exists(DATA_FILE):
        return [], None
    with open(DATA_FILE,'r',encoding='utf-8') as f:
        j = json.load(f)
    return j.get('picks', []), j.get('generated_at', None)

def format_picks(picks):
    if not picks:
        return 'No se encontraron picks disponibles hoy.'
    lines = ['Picks actuales:']
    for p in picks:
        lines.append(f"{p['away']} @ {p['home']} — odds: {p['odds']} — EV: {p['ev']}")
    return '\n'.join(lines)

def send_alerts(bot, chat_id, picks):
    alerts = []
    for p in picks:
        try:
            ev = float(p.get('ev', 0))
        except:
            ev = 0.0
        if ev >= EV_ALERT_THRESHOLD:
            alerts.append(p)
    if not alerts:
        return
    lines = ['🔥 Picks con EV alto:']
    for p in alerts:
        lines.append(f"{p['away']} @ {p['home']} — odds: {p['odds']} — EV: {p['ev']}")
    msg = '\n'.join(lines)
    try:
        bot.send_message(chat_id=chat_id, text=msg)
        print('Alert sent. Count:', len(alerts))
    except Exception as e:
        print('Error sending alert:', e)

def run_bot():
    cfg = load_config()
    if not cfg:
        return
    token = cfg.get('token')
    chat_id = cfg.get('chat_id')
    if not token or token.startswith('YOUR_'):
        print('Token not configured. Set TELEGRAM_TOKEN env var or fill telegram_config.json')
        return
    try:
        from telegram import Bot, Update
        from telegram.ext import Updater, CommandHandler
    except Exception as e:
        print('Missing python-telegram-bot:', e)
        return
    logging.basicConfig(level=logging.INFO)
    updater = Updater(token=token, use_context=True)
    dp = updater.dispatcher

    def picks_cmd(update, context):
        picks_list, gen = load_picks()
        update.message.reply_text(format_picks(picks_list))

    def rendimiento_cmd(update, context):
        update.message.reply_text('Rendimiento: pendiente — integra tus históricos en models/ para cálculo.')

    dp.add_handler(CommandHandler('picks', picks_cmd))
    dp.add_handler(CommandHandler('rendimiento', rendimiento_cmd))

    # Scheduler: refresh picks and send alerts every minute
    from pipeline.ingest import build_picks
    sched = BackgroundScheduler()
    def job_refresh():
        try:
            payload = build_picks()
            picks = payload.get('picks', [])
            bot = updater.bot
            send_alerts(bot, chat_id, picks)
        except Exception as e:
            print('Error in job_refresh:', e)
    sched.add_job(job_refresh, 'interval', minutes=1, next_run_time=None)
    sched.start()

    print('Bot running. Scheduler started (interval 1 min).')
    updater.start_polling()
    try:
        updater.idle()
    except KeyboardInterrupt:
        print('Bot stopped.')
