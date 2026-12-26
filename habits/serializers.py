from rest_framework import serializers
from .models import Habit


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = '__all__'
        read_only_fields = ['user']

    def validate(self, attrs):

        instance = self.instance

        reward = attrs.get('reward', getattr(instance, 'reward', ''))
        linked_habit = attrs.get('linked_habit', getattr(instance, 'linked_habit', None))
        is_pleasant = attrs.get('is_pleasant', getattr(instance, 'is_pleasant', False))

        if reward and linked_habit:
            raise serializers.ValidationError(
                'Нельзя одновременно указать вознаграждение и связанную привычку.'
            )
        if is_pleasant and (reward or linked_habit):
            raise serializers.ValidationError(
                'У приятной привычки не может быть вознаграждения или связанной привычки.'
            )
        if linked_habit and not linked_habit.is_pleasant:
            raise serializers.ValidationError('Связанная привычка должна быть приятной.')

        return attrs
