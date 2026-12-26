from rest_framework.permissions import BasePermission


class IsProfileOwnerOrAdmin(BasePermission):
    message = 'Вы можете работать только со своим профилем.'

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_staff or obj == request.user
