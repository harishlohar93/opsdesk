from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.http import JsonResponse
from .models import Ticket
from .serializers import TicketSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q

# Create your views here.
def health_check(request):
    return JsonResponse({
        'status': 'ok',
        'message': 'Service is running correctly',
        'version': '1.0.0'
        
    })



class TicketViewSet(viewsets.ModelViewSet):

    serializer_class = TicketSerializer

    permission_classes = [IsAuthenticated]

    http_method_names = [
        "get",
        "post",
        "put",
        "patch",
        "head",
        "options"
    ]

    def get_queryset(self):
        return Ticket.objects.filter(
            created_by=self.request.user
        )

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