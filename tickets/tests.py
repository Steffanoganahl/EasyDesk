from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from unittest.mock import patch

from accounts.models import User
from .models import Ticket


class TicketAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='usuario_test',
            email='usuario@test.cl',
            password='Password123',
            role='USER'
        )

        self.assigned_user = User.objects.create_user(
            username='asignado_test',
            email='asignado@test.cl',
            password='Password123',
            role='USER'
        )

        self.admin = User.objects.create_user(
            username='admin_test',
            email='admin@test.cl',
            password='Password123',
            role='ADMIN'
        )

        self.list_url = reverse('ticket-list-create')

        self.ticket = Ticket.objects.create(
            title='Problema de prueba',
            description='Descripción del problema.',
            created_by=self.user,
            assigned_to=self.assigned_user
        )

        self.detail_url = reverse(
            'ticket-detail',
            kwargs={'pk': self.ticket.pk}
        )

    def test_unauthenticated_user_cannot_list_tickets(self):
        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    @patch('tickets.views.GeminiService')
    def test_user_creates_ticket_assigned_to_self(self, mock_service):
        mock_service.return_value.analyze_ticket.return_value = {
            'category': 'TECHNICAL',
            'priority': 'MEDIUM',
            'summary': 'Resumen de prueba.',
            'recommendation': 'Revisar el equipo.'
        }

        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.list_url,
            {
                'title': 'Nuevo ticket',
                'description': 'Necesito soporte técnico.'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        ticket = Ticket.objects.get(title='Nuevo ticket')

        self.assertEqual(ticket.created_by, self.user)
        self.assertEqual(ticket.assigned_to, self.user)
        self.assertEqual(ticket.category, 'TECHNICAL')

    def test_assigned_user_can_view_but_cannot_modify_ticket(self):
        self.client.force_authenticate(user=self.assigned_user)

        response = self.client.get(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        response = self.client.patch(
            self.detail_url,
            {'title': 'Modificación no autorizada'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_assigned_user_cannot_delete_ticket(self):
        self.client.force_authenticate(user=self.assigned_user)

        response = self.client.delete(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertTrue(
            Ticket.objects.filter(pk=self.ticket.pk).exists()
        )

    def test_creator_can_modify_own_ticket(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.patch(
            self.detail_url,
            {'title': 'Título actualizado'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.title,
            'Título actualizado'
        )

    def test_admin_can_delete_ticket(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Ticket.objects.filter(pk=self.ticket.pk).exists()
        )

    def test_ticket_list_is_paginated(self):
        self.client.force_authenticate(user=self.user)

        for number in range(10):
            Ticket.objects.create(
                title=f'Ticket adicional {number}',
                description='Descripción de prueba.',
                created_by=self.user,
                assigned_to=self.user
            )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 11)
        self.assertEqual(len(response.data['results']), 10)
        self.assertIsNotNone(response.data['next'])
