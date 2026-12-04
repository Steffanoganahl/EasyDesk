from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import User


class UserRegistrationTests(APITestCase):

    def setUp(self):
        self.url = reverse('user-register')

        self.valid_data = {
            'username': 'usuario_prueba',
            'email': 'usuario@easydesk.cl',
            'first_name': 'Usuario',
            'last_name': 'Prueba',
            'password': 'Password123',
        }

    def test_register_user_successfully(self):
        response = self.client.post(
            self.url,
            self.valid_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(username='usuario_prueba')

        self.assertEqual(user.email, 'usuario@easydesk.cl')
        self.assertEqual(user.role, User.Role.USER)
        self.assertTrue(user.check_password('Password123'))
        self.assertNotIn('password', response.data)

    def test_registration_always_assigns_user_role(self):
        data = self.valid_data.copy()
        data['role'] = 'ADMIN'

        response = self.client.post(
            self.url,
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(username='usuario_prueba')

        self.assertEqual(user.role, User.Role.USER)

    def test_registration_rejects_short_password(self):
        data = self.valid_data.copy()
        data['password'] = '123'

        response = self.client.post(
            self.url,
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(
            User.objects.filter(username='usuario_prueba').exists()
        )

    def test_registration_rejects_duplicate_email(self):
        self.client.post(
            self.url,
            self.valid_data,
            format='json'
        )

        data = self.valid_data.copy()
        data['username'] = 'otro_usuario'
        data['email'] = 'USUARIO@EASYDESK.CL'

        response = self.client.post(
            self.url,
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(User.objects.filter(
            email__iexact='usuario@easydesk.cl'
        ).count(), 1)