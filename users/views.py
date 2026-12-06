from django.contrib.auth import get_user_model
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated

from users.permissions import IsProfileOwnerOrAdmin
from users.serializers import UserRegisterSerializer, UserSerializer

User = get_user_model()


class UserRegisterAPIView(generics.CreateAPIView):
    """Регистрация — открыта для всех."""
    serializer_class = UserRegisterSerializer
    permission_classes = [AllowAny]


class UserDetailAPIView(generics.RetrieveUpdateAPIView):
    """Профиль — владелец или админ."""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsProfileOwnerOrAdmin]

    def get_queryset(self):
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(pk=self.request.user.pk)


class UserDestroyAPIView(generics.DestroyAPIView):
    """Удаление — только админ."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]