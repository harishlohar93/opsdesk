from rest_framework.permissions import (
    BasePermission,
    SAFE_METHODS
)

from accounts.models import User


class TicketAccessPermission(BasePermission):

    message = "You do not have permission to access this ticket."

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role in User.Role.values
        )

    def has_object_permission(self, request, view, obj):

        user = request.user

        # Admin can access all tickets
        if user.role == User.Role.ADMIN:
            return True

        # Read-only operations
        if request.method in SAFE_METHODS:

            if user.role == User.Role.CUSTOMER:
                return obj.created_by_id == user.id

            if user.role == User.Role.AGENT:
                return (
                    obj.created_by_id == user.id
                    or obj.assigned_to_id == user.id
                )

        # Customers and agents can edit their own tickets
        if user.role in [
            User.Role.CUSTOMER,
            User.Role.AGENT
        ]:
            return obj.created_by_id == user.id

        return False