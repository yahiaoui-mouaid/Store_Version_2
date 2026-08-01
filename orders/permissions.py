from rest_framework.permissions import BasePermission


class IsManager(BasePermission):
    """
    Restricts access to users with the Manager role.
    Adjust the attribute/value check to match how CustomUser stores role.
    """
    message = "Only managers can access this endpoint."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (getattr(user, "role", None) == "MANAGER" or user.is_staff)
        )

    