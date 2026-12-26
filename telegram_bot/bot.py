import os
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')


import django
django.setup()


import telebot
from telebot import apihelper
from django.conf import settings
from users.models import User


apihelper.proxy = {'https': 'http://127.0.0.1:8080'}
bot = telebot.TeleBot(settings.TELEGRAM_BOT_TOKEN)


@bot.message_handler(commands=['start'])
def start(message):
    msg = bot.send_message(message.chat.id, 'Введите ваш email:')
    bot.register_next_step_handler(msg, process_email)


def process_email(message):
    email = message.text.strip().lower()
    try:
        user = User.objects.get(email=email)
        user.telegram_id = message.chat.id
        user.save(update_fields=['telegram_id'])
        bot.send_message(message.chat.id, '✅ Telegram привязан!')
    except User.DoesNotExist:
        bot.send_message(message.chat.id, '❌ Пользователь не найден.')
    except Exception as e:
        bot.send_message(message.chat.id, f'⚠️ Ошибка: {e}')


if __name__ == '__main__':
    print('🤖 Бот запущен...')
    bot.polling(none_stop=True)