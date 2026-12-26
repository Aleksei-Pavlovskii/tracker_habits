from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator

validate_duration = MaxValueValidator(120)
validate_periodicity = [MinValueValidator(1), MaxValueValidator(7)]


def validate_reward_or_linked(habit):
    """Нельзя одновременно reward и linked_habit."""
    if habit.reward and habit.linked_habit:
        raise ValidationError(
            'Нельзя одновременно указать вознаграждение и связанную привычку.'
        )


def validate_pleasant_habit(habit):
    """У приятной привычки не может быть reward/linked_habit."""
    if habit.is_pleasant and (habit.reward or habit.linked_habit):
        raise ValidationError(
            'У приятной привычки не может быть вознаграждения или связанной привычки.'
        )


def validate_linked_is_pleasant(habit):
    """Связанная привычка должна быть приятной."""
    if habit.linked_habit and not habit.linked_habit.is_pleasant:
        raise ValidationError('Связанная привычка должна быть приятной.')
