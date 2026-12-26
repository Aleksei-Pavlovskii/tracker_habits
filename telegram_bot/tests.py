from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from habits.models import Habit
from telegram_bot.tasks import send_habit_reminders

User = get_user_model()


class SendHabitRemindersTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='user@example.com', password='pass12345',
            first_name='Иван', last_name='Иванов',
            telegram_id=123456789,
        )
        self.user_no_tg = User.objects.create_user(
            email='notg@example.com', password='pass12345',
            first_name='Пётр', last_name='Петров',
        )
        self.now = timezone.localtime()
        self.current_time = self.now.time().replace(second=0, microsecond=0)

    @patch('telegram_bot.tasks.send_telegram_message')
    def test_send_reminder_for_matching_habit(self, mock_send):
        mock_send.return_value = True
        habit = Habit.objects.create(
            user=self.user, place='Дом', time=self.current_time,
            action='Зарядка', duration=60,
        )
        result = send_habit_reminders()
        mock_send.assert_called_once_with(
            self.user.telegram_id,
            f'⏰ Пора: {habit.action} в {habit.place}',
        )
        self.assertIn('Отправлено напоминаний: 1', result)

    @patch('telegram_bot.tasks.send_telegram_message')
    def test_skip_habit_without_telegram_id(self, mock_send):
        Habit.objects.create(
            user=self.user_no_tg, place='Дом', time=self.current_time,
            action='Зарядка', duration=60,
        )
        send_habit_reminders()
        mock_send.assert_not_called()

    @patch('telegram_bot.tasks.send_telegram_message')
    def test_skip_pleasant_habit(self, mock_send):
        Habit.objects.create(
            user=self.user, place='Дом', time=self.current_time,
            action='Ванна', duration=60, is_pleasant=True,
        )
        send_habit_reminders()
        mock_send.assert_not_called()

    @patch('telegram_bot.tasks.send_telegram_message')
    def test_telegram_error_does_not_crash_task(self, mock_send):
        mock_send.return_value = False
        Habit.objects.create(
            user=self.user, place='Дом', time=self.current_time,
            action='Зарядка', duration=60,
        )
        result = send_habit_reminders()
        self.assertIn('Отправлено напоминаний: 0', result)
