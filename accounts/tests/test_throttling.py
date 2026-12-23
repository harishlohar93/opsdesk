from unittest.mock import patch

from django.core.cache import cache
from rest_framework.test import APITestCase
from rest_framework.throttling import ScopedRateThrottle
from rest_framework import status

from accounts.views import LoginAPIView, RegisterAPIView


class ThrottlingTests(APITestCase):

    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def test_login_rate_limit(self):

        with patch.object(
            LoginAPIView,
            "throttle_classes",
            [ScopedRateThrottle]
        ):

            for _ in range(5):

                response = self.client.post(
                    "/api/auth/token/",
                    {
                        "username": "invalid_user",
                        "password": "wrong_password"
                    },
                    format="json"
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_401_UNAUTHORIZED
                )

            response = self.client.post(
                "/api/auth/token/",
                {
                    "username": "invalid_user",
                    "password": "wrong_password"
                },
                format="json"
            )

            self.assertEqual(
                response.status_code,
                status.HTTP_429_TOO_MANY_REQUESTS
            )

    def test_registration_rate_limit(self):

        with patch.object(
            RegisterAPIView,
            "throttle_classes",
            [ScopedRateThrottle]
        ):

            for _ in range(5):

                response = self.client.post(
                    "/api/auth/register/",
                    {},
                    format="json"
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST
                )

            response = self.client.post(
                "/api/auth/register/",
                {},
                format="json"
            )

            self.assertEqual(
                response.status_code,
                status.HTTP_429_TOO_MANY_REQUESTS
            )