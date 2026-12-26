from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import (
    validate_password
)
from django.core.exceptions import ValidationError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    confirm_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    class Meta:
        model = User

        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
            "confirm_password",
            "role"
        ]

        read_only_fields = ["id", "role"]

        extra_kwargs = {
            "email": {"required": True}
        }

    def validate(self, attrs):

        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        user = User(
            username=attrs["username"],
            email=attrs["email"],
            first_name=attrs.get("first_name", ""),
            last_name=attrs.get("last_name", "")
        )

        try:
            validate_password(attrs["password"], user=user)

        except ValidationError as error:
            raise serializers.ValidationError({
                "password": error.messages
            })

        return attrs

    def create(self, validated_data):

        validated_data.pop("confirm_password")

        return User.objects.create_user(
            **validated_data,
            role=User.Role.CUSTOMER
        )

class LogoutSerializer(serializers.Serializer):

    refresh = serializers.CharField(write_only=True)

    def validate_refresh(self, value):

        try:
            token = RefreshToken(value)

        except TokenError:
            raise serializers.ValidationError(
                "Invalid, expired or blacklisted refresh token."
            )

        user = self.context["request"].user

        if str(token.get("user_id")) != str(user.pk):
            raise serializers.ValidationError(
                "This token does not belong to you."
            )

        return value

    def save(self, **kwargs):

        try:
            token = RefreshToken(
                self.validated_data["refresh"]
            )

            token.blacklist()

        except TokenError:
            raise serializers.ValidationError({
                "refresh": "Invalid or already revoked token."
            })        
            
class CurrentUserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User

        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
        ]

        read_only_fields = fields            