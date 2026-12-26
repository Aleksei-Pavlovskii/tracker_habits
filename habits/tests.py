from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from habits.models import Habit

User = get_user_model()


class HabitCRUDTestCase(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email='owner@example.com', password='pass12345',
            first_name='Владелец', last_name='Привычек',
        )
        self.other = User.objects.create_user(
            email='other@example.com', password='pass12345',
            first_name='Другой', last_name='Пользователь',
        )
        self.habit = Habit.objects.create(
            user=self.owner, place='Дом', time='08:00',
            action='Зарядка', duration=60,
        )

    def test_list_own_habits(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get(reverse('habit-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(len(response.data['results']), 1)

    def test_list_other_sees_nothing(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.get(reverse('habit-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 0)

    def test_list_anonymous_401(self):
        response = self.client.get(reverse('habit-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_habit(self):
        self.client.force_authenticate(user=self.owner)
        data = {'place': 'Парк', 'time': '09:00', 'action': 'Прогулка', 'duration': 90}
        response = self.client.post(reverse('habit-list'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['user'], self.owner.pk)

    def test_create_habit_duration_too_long(self):
        self.client.force_authenticate(user=self.owner)
        data = {'place': 'Парк', 'time': '09:00', 'action': 'Прогулка', 'duration': 200}
        response = self.client.post(reverse('habit-list'), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_habit_reward_and_linked(self):
        pleasant = Habit.objects.create(
            user=self.owner, place='Дом', time='20:00',
            action='Ванна', duration=60, is_pleasant=True,
        )
        self.client.force_authenticate(user=self.owner)
        data = {
            'place': 'Парк', 'time': '09:00', 'action': 'Прогулка',
            'duration': 90, 'reward': 'Десерт', 'linked_habit': pleasant.pk,
        }
        response = self.client.post(reverse('habit-list'), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


    def test_retrieve_own(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get(reverse('habit-detail', args=[self.habit.pk]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_other_404(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.get(reverse('habit-detail', args=[self.habit.pk]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    def test_update_own(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.patch(
            reverse('habit-detail', args=[self.habit.pk]),
            {'action': 'Новая зарядка'},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.habit.refresh_from_db()
        self.assertEqual(self.habit.action, 'Новая зарядка')

    def test_update_other_404(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.patch(
            reverse('habit-detail', args=[self.habit.pk]),
            {'action': 'Взлом'},
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    def test_delete_own(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.delete(reverse('habit-detail', args=[self.habit.pk]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Habit.objects.filter(pk=self.habit.pk).exists())

    def test_delete_other_404(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.delete(reverse('habit-detail', args=[self.habit.pk]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    def test_public_list_only_public(self):
        Habit.objects.create(
            user=self.other, place='Парк', time='10:00',
            action='Бег', duration=60, is_public=True,
        )
        Habit.objects.create(
            user=self.other, place='Дом', time='11:00',
            action='Чтение', duration=60, is_public=False,
        )
        self.client.force_authenticate(user=self.owner)
        response = self.client.get(reverse('habit-public'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['action'], 'Бег')


    def test_pagination_page_size_5(self):
        for i in range(7):
            Habit.objects.create(
                user=self.owner, place='Дом', time='08:00',
                action=f'Привычка {i}', duration=60,
            )
        self.client.force_authenticate(user=self.owner)
        response = self.client.get(reverse('habit-list'))
        self.assertEqual(response.data['count'], 8)   # 7 + исходная
        self.assertEqual(len(response.data['results']), 5)
        self.assertIsNotNone(response.data['next'])