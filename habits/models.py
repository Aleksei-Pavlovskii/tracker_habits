from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Habit(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='habits',
        verbose_name='Пользователь',
    )
    place = models.CharField(max_length=200, verbose_name='Место')
    time = models.TimeField(verbose_name='Время')
    action = models.CharField(max_length=200, verbose_name='Действие')
    is_pleasant = models.BooleanField(default=False, verbose_name='Признак приятной привычки')
    linked_habit = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='linked_to',
        verbose_name='Связанная привычка',
    )
    periodicity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        verbose_name='Периодичность (дней)',
    )
    reward = models.CharField(max_length=200, blank=True, verbose_name='Вознаграждение')
    duration = models.PositiveIntegerField(
        validators=[MaxValueValidator(120)],
        verbose_name='Время на выполнение (сек)',
    )
    is_public = models.BooleanField(default=False, verbose_name='Признак публичности')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')

    class Meta:
        verbose_name = 'Привычка'
        verbose_name_plural = 'Привычки'
        ordering = ['-created_at']

    def clean(self):
        if self.reward and self.linked_habit:
            raise ValidationError(
                'Нельзя одновременно указать вознаграждение и связанную привычку.'
            )
        if self.is_pleasant and (self.reward or self.linked_habit):
            raise ValidationError(
                'У приятной привычки не может быть вознаграждения или связанной привычки.'
            )
        if self.linked_habit and not self.linked_habit.is_pleasant:
            raise ValidationError('Связанная привычка должна быть приятной.')

    def __str__(self):
        return f'{self.action} в {self.time} ({self.place})'

    @property
    def full_sentence(self):
        """Возвращает привычку в формате: я буду [ДЕЙСТВИЕ] в [ВРЕМЯ] в [МЕСТО]."""
        # Форматируем время в ЧЧ:ММ
        time_str = self.time.strftime('%H:%M')
        return f'Я буду {self.action} в {time_str} в {self.place}'
