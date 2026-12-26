from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated

from users.models import User
from users.permissions import IsProfileOwnerOrAdmin
from users.serializers import UserSerializer, UserRegisterSerializer


class UserRegisterAPIView(generics.CreateAPIView):
    """Регистрация нового пользователя."""
    serializer_class = UserRegisterSerializer
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Регистрация пользователя",
        description="Создает нового пользователя. Пароль автоматически хэшируется.",
        responses={201: UserRegisterSerializer, 400: OpenApiResponse(description="Ошибка валидации")}
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class UserDetailAPIView(generics.RetrieveUpdateAPIView):
    """Просмотр и редактирование профиля."""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsProfileOwnerOrAdmin]

    def get_queryset(self):
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(pk=self.request.user.pk)

    @extend_schema(
        summary="Получить профиль",
        description="Возвращает профиль пользователя. "
                    "Обычный пользователь может запросить только свой профиль (иначе 404)."
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="Обновить профиль",
        description="Обновляет профиль пользователя. Поле telegram_id доступно только для чтения."
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @extend_schema(
        summary="Частично обновить профиль"
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)


class UserDestroyAPIView(generics.DestroyAPIView):
    """Удаление пользователя (только для админа)."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]

    @extend_schema(
        summary="Удалить пользователя",
        description="Доступно только администраторам.",
        responses={204: None}
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)
