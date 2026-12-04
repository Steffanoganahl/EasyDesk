from django.conf import settings
from django.db import models


class Ticket(models.Model):

    class Category(models.TextChoices):
        TECHNICAL = 'TECHNICAL', 'Soporte técnico'
        ADMINISTRATIVE = 'ADMINISTRATIVE', 'Administrativa'
        GENERAL = 'GENERAL', 'Consulta general'
        OTHER = 'OTHER', 'Otra'

    class Priority(models.TextChoices):
        LOW = 'LOW', 'Baja'
        MEDIUM = 'MEDIUM', 'Media'
        HIGH = 'HIGH', 'Alta'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Abierta'
        IN_PROGRESS = 'IN_PROGRESS', 'En progreso'
        RESOLVED = 'RESOLVED', 'Resuelta'
        CLOSED = 'CLOSED', 'Cerrada'

    title = models.CharField(max_length=150)
    description = models.TextField()

    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.GENERAL
    )

    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )

    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.OPEN
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tickets'
    )

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tickets'
    )

    ai_summary = models.TextField(blank=True)
    ai_recommendation = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title