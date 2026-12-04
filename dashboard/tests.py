from django.urls import reverse
from django.test import TestCase
from unittest.mock import patch

from accounts.models import User
from tickets.models import Ticket


class DashboardTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='usuario_dashboard',
            email='dashboard@test.cl',
            password='Password123',
            role='USER'
        )

        self.assigned_user = User.objects.create_user(
            username='usuario_asignado',
            email='asignado@test.cl',
            password='Password123',
            role='USER'
        )

        self.admin = User.objects.create_user(
            username='admin_dashboard',
            email='admin_dashboard@test.cl',
            password='Password123',
            role='ADMIN'
        )

        self.ticket = Ticket.objects.create(
            title='Ticket de prueba',
            description='Descripción de prueba.',
            created_by=self.user,
            assigned_to=self.assigned_user
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 302)
        self.assertIn('/dashboard/login/', response.url)

    def test_login_successfully(self):
        response = self.client.post(
            reverse('login'),
            {
                'username': 'usuario_dashboard',
                'password': 'Password123'
            }
        )

        self.assertRedirects(
            response,
            reverse('dashboard')
        )

    def test_login_rejects_invalid_credentials(self):
        response = self.client.post(
            reverse('login'),
            {
                'username': 'usuario_dashboard',
                'password': 'incorrecta'
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'Usuario o contraseña incorrectos.'
        )

    @patch('dashboard.views.GeminiService')
    def test_ticket_is_created_when_ai_service_fails(self, mock_service):
        mock_service.side_effect = Exception(
            'Servicio de IA no disponible'
        )

        self.client.force_login(self.user)

        response = self.client.post(
            reverse('create_ticket'),
            {
                'title': 'Nuevo ticket desde dashboard',
                'description': 'Descripción del nuevo ticket.'
            }
        )

        self.assertRedirects(
            response,
            reverse('dashboard')
        )

        ticket = Ticket.objects.get(
            title='Nuevo ticket desde dashboard'
        )

        self.assertEqual(ticket.created_by, self.user)
        self.assertEqual(ticket.assigned_to, self.user)
        self.assertEqual(ticket.ai_summary, '')

    def test_assigned_user_can_view_but_not_edit_ticket(self):
        self.client.force_login(self.assigned_user)

        detail_response = self.client.get(
            reverse(
                'ticket_detail',
                kwargs={'ticket_id': self.ticket.id}
            )
        )

        self.assertEqual(detail_response.status_code, 200)

        edit_response = self.client.get(
            reverse(
                'edit_ticket',
                kwargs={'ticket_id': self.ticket.id}
            )
        )

        self.assertEqual(edit_response.status_code, 404)

    def test_admin_can_change_ticket_status(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse(
                'ticket_detail',
                kwargs={'ticket_id': self.ticket.id}
            ),
            {'status': 'IN_PROGRESS'}
        )

        self.assertRedirects(
            response,
            reverse(
                'ticket_detail',
                kwargs={'ticket_id': self.ticket.id}
            )
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.status,
            'IN_PROGRESS'
        )
