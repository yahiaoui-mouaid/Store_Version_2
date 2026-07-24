# accounts/serializers.py

from rest_framework import serializers
from djoser.serializers import UserCreatePasswordRetypeSerializer as BaseUserCreateSerializer
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator

phone_regex = RegexValidator(
    regex=r'^0[567]\d{8}$',
    message="Enter a valid Algerian phone number (e.g. 0550123456)."
)

username_regex = RegexValidator(
    regex=r'^[a-zA-Z0-9_.]+$',
    message="Username may only contain letters, numbers, underscores, and dots."
)

name_regex = RegexValidator(
    regex=r"^[a-zA-Z\u00C0-\u017F' -]+$",
    message="Name may only contain letters, spaces, apostrophes, and hyphens."
)


User = get_user_model()


class UserCreateSerializer(BaseUserCreateSerializer):
    class Meta(BaseUserCreateSerializer.Meta):
        model = User
        fields = ('id', 'email', 'username', 'password', 'first_name', 'last_name', 'role', 'phone_number')
        read_only_fields = ('role',)
        extra_kwargs = {
            'password': {'write_only': True},
            'phone_number': {'validators': [phone_regex]},
            'username': {'validators': [username_regex], 'min_length': 3, 'max_length': 30},
            'first_name': {'validators': [name_regex], 'max_length': 50},
            'last_name': {'validators': [name_regex], 'max_length': 50},
        }




class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'username', 'first_name', 'last_name', 'role', 'phone_number', 'is_verified', 'created_at')
        read_only_fields = ('id', 'created_at', 'is_verified', 'role')
        extra_kwargs = {
            'phone_number': {'validators': [phone_regex]},
            'first_name': {'validators': [name_regex], 'max_length': 50},
            'last_name': {'validators': [name_regex], 'max_length': 50},
        }


