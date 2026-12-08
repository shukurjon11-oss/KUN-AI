from rest_framework.permissions import BasePermission


class IsNotBlocked(BasePermission):
    message = "Akkauntingiz bloklangan. Qo‘llab-quvvatlash xizmatiga murojaat qiling."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and not getattr(user, "is_blocked", False))
