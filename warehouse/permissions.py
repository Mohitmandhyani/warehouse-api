from rest_framework.permissions import BasePermission


def get_user_role(user):
    if not user or not user.is_authenticated:
        return None

    if user.is_superuser:
        return "Admin"

    try:
        return user.userprofile.role
    except Exception:
        return None


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return get_user_role(request.user) == "Admin"


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        role = get_user_role(request.user)

        if role == "Admin":
            return True

        return role == "Auditor" and request.method in [
            "GET", "HEAD", "OPTIONS"
        ]


class IsAdminOrTechnician(BasePermission):
    def has_permission(self, request, view):
        role = get_user_role(request.user)

        return role in ["Admin", "Technician"]