from urllib.parse import parse_qs

from django.contrib.auth.models import AnonymousUser
from channels.db import database_sync_to_async

from rest_framework_simplejwt.authentication import (
    JWTAuthentication
)
from rest_framework_simplejwt.exceptions import (
    InvalidToken,
    AuthenticationFailed,
    TokenError
)


@database_sync_to_async
def get_user_from_token(token):

    try:
        jwt_auth = JWTAuthentication()

        validated_token = jwt_auth.get_validated_token(token)

        return jwt_auth.get_user(validated_token)

    except (InvalidToken, AuthenticationFailed, TokenError):
        return AnonymousUser()


class JWTAuthMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        scope = dict(scope)

        query_params = parse_qs(
            scope["query_string"].decode()
        )

        token = query_params.get("token", [None])[0]

        scope["user"] = AnonymousUser()

        if token:
            scope["user"] = await get_user_from_token(token)

        return await self.app(scope, receive, send)