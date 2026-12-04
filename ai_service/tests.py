from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from unittest.mock import patch

from accounts.models import User


class AIAnalysisTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='usuario_ia',
            email='usuario_ia@test.cl',
            password='Password123',
            role='USER'
        )

        self.url = reverse('ai-analyze')

        self.valid_data = {
            'title': 'Problema con el computador',
            'description': 'El equipo no enciende.'
        }

        self.client.force_authenticate(user=self.user)

    def test_ai_analysis_successfully(self):
        expected_result = {
            'category': 'TECHNICAL',
            'priority': 'HIGH',
            'summary': 'El computador no enciende.',
            'recommendation': 'Revisar la alimentación eléctrica.'
        }

        with patch('ai_service.views.GeminiService') as mock_service:
            mock_service.return_value.analyze_ticket.return_value = expected_result

            response = self.client.post(
                self.url,
                self.valid_data,
                format='json'
            )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['analysis'], expected_result)

    def test_ai_analysis_requires_title_and_description(self):
        response = self.client.post(
            self.url,
            {'title': 'Solicitud sin descripción'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_ai_analysis_returns_502_for_invalid_response(self):
        with patch('ai_service.views.GeminiService') as mock_service:
            mock_service.return_value.analyze_ticket.side_effect = ValueError

            response = self.client.post(
                self.url,
                self.valid_data,
                format='json'
            )

        self.assertEqual(
            response.status_code,
            status.HTTP_502_BAD_GATEWAY
        )

    def test_ai_analysis_returns_503_when_service_fails(self):
        with patch('ai_service.views.GeminiService') as mock_service:
            mock_service.side_effect = Exception('Servicio no disponible')

            response = self.client.post(
                self.url,
                self.valid_data,
                format='json'
            )

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE
        )

    def test_ai_analysis_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            self.url,
            self.valid_data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
