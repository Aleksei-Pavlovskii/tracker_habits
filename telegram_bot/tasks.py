from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from telegram_bot.services import send_telegram_message


@shared_task
def send_habit_reminders():
    """
    Каждую минуту: находит привычки, у которых time == текущее время,
    и отправляет напоминание в Telegram.
    """
    now = timezone.localtime()
    current_time = now.time().replace(second=0, microsecond=0)

    habits = Habit.objects.filter(
        time=current_time,
        user__telegram_id__isnull=False,
        is_pleasant=False,
    ).select_related('user')

    sent = 0
    for habit in habits:
        success = send_telegram_message(
            habit.user.telegram_id,
            f'⏰ Пора: {habit.full_sentence}',
        )
        if success:
            sent += 1

    return f'Отправлено напоминаний: {sent}'
