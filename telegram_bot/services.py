import telebot
from django.conf import settings

_bot = None


def get_bot():
    """Ленивая инициализация бота — создаётся только при реальной отправке."""
    global _bot
    if _bot is None:
        _bot = telebot.TeleBot(settings.TELEGRAM_BOT_TOKEN)
    return _bot


def send_telegram_message(chat_id, text):
    """Отправляет сообщение в Telegram. Возвращает True/False."""
    if not chat_id:
        return False
    try:
        get_bot().send_message(chat_id, text)
        return True
    except Exception:
        return False
