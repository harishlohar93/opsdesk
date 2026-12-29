from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.http import JsonResponse
from .models import Ticket
from django.db.models import Count, Q
from accounts.models import User
from .permissions import TicketAccessPermission
from .serializers import TicketCommentSerializer

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from .serializers import (
    TicketSerializer,
    TicketAssignmentSerializer,
    TicketStatusSerializer
)
import logging

logger = logging.getLogger(__name__)

from .services import (
    assign_ticket,
    update_ticket_status,
    InvalidTicketAssignment,
    InvalidStatusTransition,
    TicketPermissionDenied
)
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.core.cache import cache
from .cache_utils import get_stats_cache_key

from .notifications import send_user_notification

# Create your views here.
def health_check(request):
    return JsonResponse({
        'status': 'ok',
        'message': 'Service is running correctly',
        'version': '1.0.0'
        
    })

from django.db import transaction
from .tasks import send_ticket_created_email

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

        ticket = serializer.save(
            created_by=self.request.user
        )

        transaction.on_commit(
            lambda: send_user_notification(
                ticket.created_by_id,
                {
                    "type": "ticket_created",
                    "ticket_id": ticket.id,
                    "message": (
                        f"Ticket #{ticket.id} created successfully."
                    )
                }
            )
        )

        transaction.on_commit(
            lambda: send_ticket_created_email.delay(
                ticket.id
            )
        )
        
    @action(detail=False, methods=["get"])
    def stats(self, request):

        cache_key = get_stats_cache_key(request.user)

        # Check Redis
        cached_stats = cache.get(cache_key)

        if cached_stats is not None:
            logger.debug(
            "Ticket stats cache HIT for user_id=%s",
            request.user.id
            )
            return Response(cached_stats)

        # Query PostgreSQL
        logger.debug("Ticket stats cache MISS for user_id=%s", request.user.id)

        queryset = self.get_queryset()

        stats = queryset.aggregate(
            total=Count("id"),

            open=Count(
                "id", filter=Q(status="OPEN")
            ),

            in_progress=Count(
                "id", filter=Q(status="IN_PROGRESS")
            ),

            resolved=Count(
                "id", filter=Q(status="RESOLVED")
            ),

            closed=Count(
                "id", filter=Q(status="CLOSED")
            ),
        )

        # Store the result in Redis
        cache.set(cache_key, stats, timeout=60)

        return Response(stats)
    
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
        
    def perform_create(self, serializer):

        ticket = serializer.save(
            created_by=self.request.user
        )

        def notify_ticket_created():

            # Notify the customer
            send_user_notification(
                ticket.created_by_id,
                {
                    "type": "ticket_created",
                    "ticket_id": ticket.id,
                    "message": (
                        f"Ticket #{ticket.id} created successfully."
                    )
                }
            )

            # Retrieve all active admins
            admin_ids = User.objects.filter(
                role=User.Role.ADMIN,
                is_active=True
            ).exclude(
                id=ticket.created_by_id
            ).values_list("id", flat=True)

            # Notify all active admins
            for admin_id in admin_ids:
                send_user_notification(
                    admin_id,
                    {
                        "type": "ticket_created",
                        "ticket_id": ticket.id,
                        "message": (
                            f"New ticket #{ticket.id}: {ticket.title}"
                        )
                    }
                )

        transaction.on_commit(notify_ticket_created)

        transaction.on_commit(
            lambda: send_ticket_created_email.delay(
                ticket.id
            )
        )

        logger.info(
            "Ticket created: ticket_id=%s, user_id=%s",
            ticket.id,
            ticket.created_by_id
        )

    
    @action(detail=True, methods=["get", "post"])
    def comments(self, request, pk=None):

        ticket = self.get_object()

        if request.method == "GET":

            comments = ticket.comments.select_related("user")

            serializer = TicketCommentSerializer(
                comments,
                many=True
            )

            return Response(serializer.data)

        serializer = TicketCommentSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        serializer.save(
            ticket=ticket,
            user=request.user
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )
        
    filter_backends = [
    DjangoFilterBackend,
    SearchFilter,
    OrderingFilter
    ]

    filterset_fields = [
        "status",
        "priority",
        "team",
        "assigned_to"
    ]

    search_fields = [
        "title",
        "description"
    ]

    ordering_fields = [
        "created_at",
        "updated_at",
        "priority"
    ]

    ordering = ["-created_at"]    