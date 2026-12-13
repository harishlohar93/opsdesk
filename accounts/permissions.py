from rest_framework.permissions import BasePermission
from django.contrib.auth import get_user_model
from .models import User


class IsCustomer(BasePermission):

    message = "Customer access is required."

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role == User.Role.CUSTOMER
        )


class IsAgent(BasePermission):

    message = "Support agent access is required."

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role == User.Role.AGENT
        )


class IsOpsAdmin(BasePermission):

    message = "Administrator access is required."

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class IsAgentOrAdmin(BasePermission):

    message = "Agent or administrator access is required."

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role in [
                User.Role.AGENT,
                User.Role.ADMIN
            ]
        )