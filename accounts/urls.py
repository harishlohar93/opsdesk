from django.urls import path
from .views import RegisterAPIView, LogoutAPIView
from .views import CurrentUserAPIView, AssignmentOptionsAPIView

urlpatterns = [
        path(
            "register/",
            RegisterAPIView.as_view(),
            name="register"
        ),
        path(
            "logout/",
            LogoutAPIView.as_view(),
            name="logout"
        ),
        path(
            "me/",
            CurrentUserAPIView.as_view(),
            name="current_user"
        ),
        path(
            "assignment-options/",
            AssignmentOptionsAPIView.as_view(),
            name="assignment_options"
        )
]