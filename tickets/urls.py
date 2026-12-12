from django.urls import path
from .views import health_check
from rest_framework.routers import DefaultRouter
from .views import TicketViewSet


urlpatterns = [
    path("health/", health_check, name="health-check"),
]

router = DefaultRouter()

router.register(
    r"tickets",
    TicketViewSet,
    basename="ticket"
)

urlpatterns += router.urls