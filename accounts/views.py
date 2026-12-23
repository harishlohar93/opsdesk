from rest_framework import generics
from rest_framework.permissions import AllowAny
from .serializers import RegisterSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .serializers import LogoutSerializer
from rest_framework_simplejwt.views import TokenObtainPairView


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