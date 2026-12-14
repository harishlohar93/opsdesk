from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.http import JsonResponse
from .models import Ticket
from .serializers import TicketSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q
from accounts.models import User
from .permissions import TicketAccessPermission


from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from .serializers import (
    TicketSerializer,
    TicketAssignmentSerializer,
    TicketStatusSerializer
)

from .services import (
    assign_ticket,
    update_ticket_status,
    InvalidTicketAssignment,
    InvalidStatusTransition,
    TicketPermissionDenied
)

# Create your views here.
def health_check(request):
    return JsonResponse({
        'status': 'ok',
        'message': 'Service is running correctly',
        'version': '1.0.0'
        
    })



class TicketViewSet(viewsets.ModelViewSet):

    serializer_class = TicketSerializer

    permission_classes = [TicketAccessPermission]

    http_method_names = [
        "get",
        "post",
        "put",
        "patch",
        "head",
        "options"
    ]

    def get_queryset(self):

        user = self.request.user

        if not user.is_authenticated:
            return Ticket.objects.none()

        if user.role == User.Role.ADMIN:

            return Ticket.objects.all()

        if user.role == User.Role.AGENT:

            return Ticket.objects.filter(
                Q(created_by=user)
                | Q(assigned_to=user)
            )

        if user.role == User.Role.CUSTOMER:

            return Ticket.objects.filter(
                created_by=user
            )

        return Ticket.objects.none()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
        
    @action(detail=False, methods=["get"])
    def stats(self, request):

        queryset = self.get_queryset()

        data = queryset.aggregate(
            total=Count("id"),

            open=Count(
                "id",
                filter=Q(status=Ticket.Status.OPEN)
            ),

            in_progress=Count(
                "id",
                filter=Q(status=Ticket.Status.IN_PROGRESS)
            ),

            resolved=Count(
                "id",
                filter=Q(status=Ticket.Status.RESOLVED)
            ),

            closed=Count(
                "id",
                filter=Q(status=Ticket.Status.CLOSED)
            )
        )

        return Response(data)
    
    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):

        ticket = self.get_object()

        serializer = TicketAssignmentSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        try:
            updated_ticket = assign_ticket(
                ticket_id=ticket.id,
                agent_id=serializer.validated_data["agent_id"],
                team_id=serializer.validated_data["team_id"],
                user=request.user
            )

        except TicketPermissionDenied as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_403_FORBIDDEN
            )

        except InvalidTicketAssignment as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            TicketSerializer(updated_ticket).data,
            status=status.HTTP_200_OK
        )
        

    @action(
        detail=True,
        methods=["post"],
        url_path="change-status"
    )
    def change_status(self, request, pk=None):

        ticket = self.get_object()

        serializer = TicketStatusSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        try:
            updated_ticket = update_ticket_status(
                ticket_id=ticket.id,
                new_status=serializer.validated_data["status"],
                user=request.user
            )

        except TicketPermissionDenied as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_403_FORBIDDEN
            )

        except InvalidStatusTransition as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            TicketSerializer(updated_ticket).data,
            status=status.HTTP_200_OK
        )
        
    def perform_update(self, serializer):

        instance = serializer.instance

        fields = list(serializer.validated_data.keys())

        for field, value in serializer.validated_data.items():
            setattr(instance, field, value)

        instance.save(
            update_fields=[*fields, "updated_at"]
        )