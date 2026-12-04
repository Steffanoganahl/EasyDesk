
from rest_framework import serializers
from .models import User


class UserRegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'password',
        )
        read_only_fields = ('id',)

    def validate_email(self, value):
        email = value.strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError(
                'Este correo electrónico ya está registrado.'
            )

        return email

    def create(self, validated_data):
        password = validated_data.pop('password')

        user = User(**validated_data)
        user.role = User.Role.USER
        user.set_password(password)
        user.save()

        return user
