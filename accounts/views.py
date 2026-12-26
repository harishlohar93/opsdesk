from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .serializers import LogoutSerializer, RegisterSerializer, CurrentUserSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from accounts.models import User
from teams.models import Team
from django.db.models import Prefetch
from rest_framework.exceptions import PermissionDenied


class LoginAPIView(TokenObtainPairView):
    throttle_scope = "login"


class RegisterAPIView(generics.CreateAPIView):
    
    serializer_class = RegisterSerializer

    permission_classes = [AllowAny]
    
    throttle_scope = "register"
    
class LogoutAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = LogoutSerializer(
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)

        serializer.save()

        return Response(
            {"message": "Successfully logged out."},
            status=status.HTTP_200_OK
        )    
        
class CurrentUserAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        serializer = CurrentUserSerializer(
            request.user
        )

        return Response(serializer.data)        
    
class AssignmentOptionsAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        if not request.user.is_active or request.user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        teams = Team.objects.prefetch_related(
            Prefetch(
                "members",
                queryset=User.objects.filter(
                    role="AGENT",
                    is_active=True
                ),
                to_attr="available_agents"
            )
        ).order_by("name")

        data = [
            {
                "id": team.id,
                "name": team.name,
                "agents": [
                    {
                        "id": agent.id,
                        "username": agent.username
                    }
                    for agent in team.available_agents
                ]
            }
            for team in teams
        ]

        return Response(data)    