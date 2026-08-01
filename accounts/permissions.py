from rest_framework import permissions

class IsManagerOrReadOnly(permissions.BasePermission):
    """
    Custom permission: Anyone can read (GET), but only managers can write (POST, PATCH, DELETE).
    """
    def has_permission(self, request, view):
        # 1. Always allow safe, read-only requests (GET, HEAD, OPTIONS)
        if request.method in permissions.SAFE_METHODS:
            return True

        # 2. For write requests, verify the user is logged in and is a manager
        return bool(
            request.user and 
            request.user.is_authenticated and 
            getattr(request.user, 'role', None) == 'manager'
        )


    