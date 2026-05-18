from rest_framework.permissions import BasePermission


def get_user_role(user):
    if not user.is_authenticated:
        return None

    if user.is_superuser:
        return 'admin'

    if hasattr(user, 'profile'):
        return user.profile.role

    return None


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return get_user_role(request.user) == 'admin'


class IsAdminOrRegistrar(BasePermission):
    def has_permission(self, request, view):
        return get_user_role(request.user) in ['admin', 'registrar']


class IsAdminDoctorOrRegistrar(BasePermission):
    def has_permission(self, request, view):
        return get_user_role(request.user) in ['admin', 'doctor', 'registrar']


class IsDoctorRole(BasePermission):
    def has_permission(self, request, view):
        return get_user_role(request.user) == 'doctor'