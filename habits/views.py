from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets, permissions
from rest_framework.decorators import action

from .models import Habit
from .paginators import HabitPaginator
from .permissions import IsOwner
from .serializers import HabitSerializer


@extend_schema_view(
    list=extend_schema(summary="Список своих привычек",
                       description="Возвращает привычки текущего пользователя с пагинацией (5 на страницу)."),
    create=extend_schema(summary="Создать привычку", description="Создает новую привычку для текущего пользователя."),
    retrieve=extend_schema(summary="Получить привычку", description="Доступно только владельцу."),
    update=extend_schema(summary="Обновить привычку", description="Доступно только владельцу."),
    partial_update=extend_schema(summary="Частично обновить привычку", description="Доступно только владельцу."),
    destroy=extend_schema(summary="Удалить привычку", description="Доступно только владельцу."),
)
class HabitViewSet(viewsets.ModelViewSet):
    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    pagination_class = HabitPaginator

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @extend_schema(
        summary="Список публичных привычек",
        description="Возвращает публичные привычки других пользователей (только для чтения).",
        responses={200: HabitSerializer(many=True)}
    )
    @action(
        detail=False,
        methods=['get'],
        permission_classes=[permissions.IsAuthenticated],
    )
    def public(self, request):
        queryset = Habit.objects.filter(is_public=True).exclude(user=request.user)
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
