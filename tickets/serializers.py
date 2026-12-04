from rest_framework import serializers
from accounts.models import User
from .models import Ticket


class TicketSerializer(serializers.ModelSerializer):

    created_by = serializers.ReadOnlyField(
        source='created_by.username'
    )

    assigned_to = serializers.SlugRelatedField(
        slug_field='username',
        queryset=User.objects.filter(is_active=True),
        required=False,
        allow_null=True
    )

    class Meta:
        model = Ticket

        fields = (
            'id',
            'title',
            'description',
            'category',
            'priority',
            'status',
            'created_by',
            'assigned_to',
            'ai_summary',
            'ai_recommendation',
            'created_at',
            'updated_at',
        )

        read_only_fields = (
            'id',
            'created_by',
            'ai_summary',
            'ai_recommendation',
            'created_at',
            'updated_at',
        )

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')

        if request and request.user.role != 'ADMIN':
            fields['assigned_to'].read_only = True

        return fields