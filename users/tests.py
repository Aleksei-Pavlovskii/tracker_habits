from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class UserTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='a@a.com', password='pass12345',
            first_name='A', last_name='B',
        )
        self.other = User.objects.create_user(
            email='b@b.com', password='pass12345',
            first_name='C', last_name='D',
        )

    def test_register(self):
        response = self.client.post(reverse('users:user-register'), {
            'email': 'new@a.com', 'password': 'strongpass123',
            'first_name': 'N', 'last_name': 'U',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email='new@a.com')
        self.assertTrue(user.check_password('strongpass123'))

    def test_register_weak_password(self):
        response = self.client.post(reverse('users:user-register'), {
            'email': 'weak@a.com', 'password': '123',
            'first_name': 'W', 'last_name': 'P',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_duplicate_email(self):
        response = self.client.post(reverse('users:user-register'), {
            'email': 'a@a.com', 'password': 'strongpass123',
            'first_name': 'D', 'last_name': 'E',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_telegram_id_read_only(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            reverse('users:user-detail', args=[self.user.pk]),
            {'telegram_id': 999},
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertIsNone(self.user.telegram_id)

    def test_get_own_profile(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse('users:user-detail', args=[self.user.pk]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], self.user.email)

    def test_get_other_profile_404(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.get(reverse('users:user-detail', args=[self.user.pk]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_login_returns_jwt(self):
        response = self.client.post(reverse('users:token_obtain_pair'), {
            'email': 'a@a.com', 'password': 'pass12345',
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
