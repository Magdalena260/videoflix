from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

from rest_framework import serializers

from .utils import find_active_user


class RegistrationSerializer(serializers.Serializer):
    """Validate registration data and create inactive users."""

    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True, trim_whitespace=False
    )
    confirmed_password = serializers.CharField(
        write_only=True, trim_whitespace=False
    )

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "This email is already registered."
            )
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["confirmed_password"]:
            raise serializers.ValidationError(
                {"confirmed_password": "Passwords do not match."}
            )
        return attrs

    def create(self, validated_data):
        email = validated_data["email"]
        return User.objects.create_user(
            username=email,
            email=email,
            password=validated_data["password"],
            is_active=False,
        )


class LoginSerializer(serializers.Serializer):
    """Validate credentials of active users."""

    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True, trim_whitespace=False
    )

    def validate(self, attrs):
        user = find_active_user(attrs["email"])
        if not user or not user.check_password(attrs["password"]):
            raise serializers.ValidationError(
                "Invalid email or password."
            )
        attrs["user"] = user
        return attrs


class PasswordResetSerializer(serializers.Serializer):
    """Validate password reset requests."""

    email = serializers.EmailField()


class PasswordConfirmSerializer(serializers.Serializer):
    """Validate new passwords during password reset."""

    new_password = serializers.CharField(
        write_only=True, trim_whitespace=False
    )
    confirm_password = serializers.CharField(
        write_only=True, trim_whitespace=False
    )

    def validate_new_password(self, value):
        validate_password(value)
        return value

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )
        return attrs
