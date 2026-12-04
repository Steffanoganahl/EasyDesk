import logging

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.exceptions import APIException

from .services import GeminiService


class AIAnalysisView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):

        title = request.data.get('title')
        description = request.data.get('description')

        if not title or not description:
            return Response(
                {
                    'error': 'El título y la descripción son obligatorios.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            service = GeminiService()

            result = service.analyze_ticket(
                title,
                description
            )

            return Response(
                {
                    'message': 'Análisis realizado correctamente.',
                    'analysis': result
                },
                status=status.HTTP_200_OK
            )

        except ValueError:
            return Response(
                {
                    'error': 'La IA devolvió una respuesta no válida.'
                },
                status=status.HTTP_502_BAD_GATEWAY
            )

        except Exception:
          import logging
          logging.exception('Error al comunicarse con Gemini.')

        return Response(
             {'error': 'El servicio de IA no está disponible.'},
             status=status.HTTP_503_SERVICE_UNAVAILABLE
    )