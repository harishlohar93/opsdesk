from rest_framework.test import APITestCase
from rest_framework import status
from datetime import timedelta
from rest_framework_simplejwt.tokens import AccessToken
from accounts.models import User
from rest_framework_simplejwt.tokens import RefreshToken

class AuthenticationAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            username="auth_customer",
            email="customer@example.com",
            password="TestPassword123",
            role=User.Role.CUSTOMER
        )

    def get_tokens(self):

        response = self.client.post(
            "/api/auth/token/",
            {
                "username": "auth_customer",
                "password": "TestPassword123"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        return response.data
    
    def test_valid_login_returns_tokens(self):

        tokens = self.get_tokens()

        self.assertIn("access", tokens)
        self.assertIn("refresh", tokens)

        self.assertTrue(tokens["access"])
        self.assertTrue(tokens["refresh"])
        
        
    def test_invalid_password_returns_401(self):

        response = self.client.post(
            "/api/auth/token/",
            {
                "username": "auth_customer",
                "password": "WrongPassword"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

        self.assertNotIn("access", response.data)
        
        
    def test_missing_password_returns_400(self):

        response = self.client.post(
            "/api/auth/token/",
            {
                "username": "auth_customer"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        
        
    def test_valid_access_token_allows_api_access(self):

        tokens = self.get_tokens()

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
        )

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
        
        
    def test_invalid_access_token_returns_401(self):

        self.client.credentials(
            HTTP_AUTHORIZATION="Bearer invalid-token"
        )

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
        
        
        
    def test_refresh_token_cannot_access_tickets(self):

        tokens = self.get_tokens()

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['refresh']}"
        )

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
        
    def test_expired_access_token_returns_401(self):

        token = AccessToken.for_user(self.user)

        token.set_exp(
            lifetime=timedelta(seconds=-60)
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {str(token)}"
        )

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
        
    def test_refresh_token_generates_new_tokens(self):

        tokens = self.get_tokens()

        response = self.client.post(
            "/api/auth/token/refresh/",
            {
                "refresh": tokens["refresh"]
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        self.assertNotEqual(
            response.data["refresh"],
            tokens["refresh"]
        )
        
    def test_old_refresh_token_cannot_be_reused(self):

        tokens = self.get_tokens()

        first_response = self.client.post(
            "/api/auth/token/refresh/",
            {"refresh": tokens["refresh"]},
            format="json"
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK
        )

        second_response = self.client.post(
            "/api/auth/token/refresh/",
            {"refresh": tokens["refresh"]},
            format="json"
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
        
        
    def test_logout_blacklists_refresh_token(self):

        tokens = self.get_tokens()

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
        )

        response = self.client.post(
            "/api/auth/logout/",
            {"refresh": tokens["refresh"]},
            format="json"
        )

        self.assertIn(
            response.status_code,
            [
                status.HTTP_200_OK,
                status.HTTP_204_NO_CONTENT
            ]
        )

        self.client.credentials()

        refresh_response = self.client.post(
            "/api/auth/token/refresh/",
            {"refresh": tokens["refresh"]},
            format="json"
        )

        self.assertEqual(
            refresh_response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )    
        
    def test_logout_without_authentication_returns_401(self):

        user = User.objects.create_user(
            username="logout_user",
            password="StrongPassword@123"
        )
        refresh = RefreshToken.for_user(user)

        response = self.client.post(
            "/api/auth/logout/",
            {
                "refresh": str(refresh)
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
    
        
class RegistrationAPITests(APITestCase):

    def test_user_can_register(self):

            response = self.client.post(
                "/api/auth/register/",
                {
                    "username": "new_customer",
                    "email": "new@example.com",
                    "password": "StrongPassword@123",
                    "confirm_password": "StrongPassword@123"
                },
                format="json"
            )

            self.assertEqual(
                response.status_code,
                status.HTTP_201_CREATED
            )

            user = User.objects.get(
                username="new_customer"
            )

            self.assertEqual(
                user.role,
                User.Role.CUSTOMER
            )

            self.assertTrue(
                user.check_password("StrongPassword@123")
            )

            self.assertNotIn("password", response.data)
            self.assertNotIn("confirm_password", response.data)
            
    def test_registration_cannot_create_admin(self):

            response = self.client.post(
                "/api/auth/register/",
                {
                    "username": "fake_admin",
                    "email": "fake@example.com",
                    "password": "StrongPassword@123",
                    "confirm_password": "StrongPassword@123",
                    "role": "ADMIN"
                },
                format="json"
            )

            self.assertEqual(
                response.status_code,
                status.HTTP_201_CREATED
            )

            user = User.objects.get(
                username="fake_admin"
            )

            self.assertEqual(
                user.role,
                User.Role.CUSTOMER
            )        
            
    def test_registration_with_mismatched_passwords_returns_400(self):

        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "mismatch_user",
                "email": "mismatch@example.com",
                "password": "StrongPassword@123",
                "confirm_password": "DifferentPassword@123"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertFalse(
            User.objects.filter(username="mismatch_user").exists()
        )

    def test_registration_with_existing_username_returns_400(self):

        User.objects.create_user(
            username="existing_customer",
            email="existing@example.com",
            password="StrongPassword@123"
        )

        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "existing_customer",
                "email": "different@example.com",
                "password": "StrongPassword@123",
                "confirm_password": "StrongPassword@123"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_registration_with_weak_password_returns_400(self):

        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "weak_pass_user",
                "email": "weak@example.com",
                "password": "12345678",
                "confirm_password": "12345678"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertFalse(
            User.objects.filter(username="weak_pass_user").exists()
        )
            