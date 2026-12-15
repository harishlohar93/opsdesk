from rest_framework.permissions import (
    BasePermission,
    SAFE_METHODS
)

from accounts.models import User


class TicketAccessPermission(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not (
            user.is_authenticated
            and user.is_active
            and user.role in User.Role.values
        ):
            return False

        if view.action == "assign":
            return user.role == User.Role.ADMIN

        return True

    def has_object_permission(
        self, request, view, obj
    ):

        user = request.user

        is_owner = obj.created_by_id == user.id

        is_assigned_agent = (
            user.role == User.Role.AGENT
            and obj.assigned_to_id == user.id
        )

        if user.role == User.Role.ADMIN:
            return True

        if view.action == "assign":
            return False

        if view.action in ["change_status", "comments"]:
            return is_owner or is_assigned_agent

        if request.method in SAFE_METHODS:
            return is_owner or is_assigned_agent

        return is_owner