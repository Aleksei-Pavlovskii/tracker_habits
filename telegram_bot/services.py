import telebot
from django.conf import settings

bot = telebot.TeleBot(settings.TELEGRAM_BOT_TOKEN)


def send_telegram_message(chat_id, text):
    """Отправляет сообщение в Telegram. Возвращает True/False."""
    if not chat_id:
        return False
    try:
        bot.send_message(chat_id, text)
        return True
    except Exception:
        return False
