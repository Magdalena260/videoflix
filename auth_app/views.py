
from django.contrib.auth import get_user_model
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode

from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .emails import send_activation_email
from .serializers import RegistrationSerializer
from .tokens import account_activation_token


class RegistrationView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        user = serializer.save()
        send_activation_email(user, self.request)


class ActivationView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, uidb64, token):
        try:
            user_id = force_str(urlsafe_base64_decode(uidb64))
            user = get_user_model().objects.get(pk=user_id)
        except (ValueError, TypeError, OverflowError):
            return self.invalid_link()

        except get_user_model().DoesNotExist:
            return self.invalid_link()

        if not account_activation_token.check_token(user, token):
            return self.invalid_link()

        user.is_active = True
        user.save(update_fields=["is_active"])

        return Response(
            {"detail": "Account activated successfully."},
            status=status.HTTP_200_OK,
        )

    def invalid_link(self):
        return Response(
            {"detail": "Invalid or expired activation link."},
            status=status.HTTP_400_BAD_REQUEST,
        )
