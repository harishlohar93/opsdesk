from django.urls import path
from .views import health_check
from .views import TicketListCreateAPIView

urlpatterns = [
    path("health/", health_check, name="health-check"),
    path(
    "tickets/",
    TicketListCreateAPIView.as_view(),
    name="ticket-list-create"),
]