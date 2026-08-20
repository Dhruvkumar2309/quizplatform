from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    message = 'Only student accounts can use this endpoint.'

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and not request.user.is_staff)


class IsAdmin(BasePermission):
    message = 'Administrator access is required.'

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)
