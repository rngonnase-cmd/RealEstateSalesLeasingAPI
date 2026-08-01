from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Allows access only to admin role users."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)


class IsAgent(permissions.BasePermission):
    """Allows access only to agent role users."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_agent)


class IsApprovedAgent(permissions.BasePermission):
    """Allows access only to agents whose AgentProfile has been approved."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated and request.user.is_agent):
            return False
        profile = getattr(request.user, "agent_profile", None)
        return bool(profile and profile.status == profile.Status.APPROVED)


class IsAdminOrReadOnly(permissions.BasePermission):
    """Read-only for everyone, write access restricted to admins."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)


class IsOwnerOrAdmin(permissions.BasePermission):
    """Object-level permission: only the owner (created_by) or an admin may edit."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.is_admin:
            return True
        owner = getattr(obj, "created_by", None) or getattr(obj, "agent", None) or getattr(obj, "user", None)
        return owner == request.user
