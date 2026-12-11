from django.shortcuts import render
from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import Ticket
from .serializers import TicketSerializer

# Create your views here.
def health_check(request):
    return JsonResponse({
        'status': 'ok',
        'message': 'Service is running correctly',
        'version': '1.0.0'
        
    })

class TicketListCreateAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        tickets = Ticket.objects.filter(
            created_by=request.user
        )

        serializer = TicketSerializer(
            tickets,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def post(self, request):

        serializer = TicketSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        serializer.save(created_by=request.user)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )