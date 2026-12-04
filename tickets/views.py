import logging

from django.db.models import Q

from rest_framework import generics, permissions
from rest_framework.permissions import BasePermission, SAFE_METHODS

from .models import Ticket
from .serializers import TicketSerializer
from ai_service.services import GeminiService


logger = logging.getLogger(__name__)


class IsAdminOrCreatorForWrite(BasePermission):

    def has_object_permission(self, request, view, obj):

        if request.method in SAFE_METHODS:
            return True

        if request.user.role == 'ADMIN':
            return True

        return obj.created_by_id == request.user.id


class TicketListCreateView(generics.ListCreateAPIView):

    serializer_class = TicketSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.role == 'ADMIN':
            return Ticket.objects.select_related(
                'created_by',
                'assigned_to'
            ).all().order_by('-created_at', '-id')

        return Ticket.objects.filter(
            Q(created_by=user) | Q(assigned_to=user)
        ).select_related(
            'created_by',
            'assigned_to'
        ).distinct().order_by('-created_at', '-id')

    def perform_create(self, serializer):
        user = self.request.user

        if user.role == 'ADMIN':
            ticket = serializer.save(created_by=user)
        else:
            ticket = serializer.save(
                created_by=user,
                assigned_to=user
            )

        try:
            service = GeminiService()

            analysis = service.analyze_ticket(
                ticket.title,
                ticket.description
            )

            ticket.category = analysis['category']
            ticket.priority = analysis['priority']
            ticket.ai_summary = analysis['summary']
            ticket.ai_recommendation = analysis['recommendation']

            ticket.save(update_fields=[
                'category',
                'priority',
                'ai_summary',
                'ai_recommendation',
                'updated_at',
            ])

        except Exception:
            logger.exception(
                'No fue posible analizar el ticket %s con Gemini.',
                ticket.id
            )


class TicketDetailView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = TicketSerializer

    permission_classes = [
        permissions.IsAuthenticated,
        IsAdminOrCreatorForWrite
    ]

    def get_queryset(self):
        user = self.request.user

        if user.role == 'ADMIN':
            return Ticket.objects.select_related(
                'created_by',
                'assigned_to'
            ).all().order_by('-created_at', '-id')

        return Ticket.objects.filter(
            Q(created_by=user) | Q(assigned_to=user)
        ).select_related(
            'created_by',
            'assigned_to'
        ).distinct().order_by('-created_at', '-id')