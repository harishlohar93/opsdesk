from celery import shared_task
from django.core.mail import send_mail
from smtplib import SMTPServerDisconnected, SMTPConnectError
from .models import Ticket


@shared_task(
    autoretry_for=(
        SMTPServerDisconnected,
        SMTPConnectError,
        ConnectionError,
        TimeoutError,
    ),
    retry_kwargs={"max_retries": 3},
    retry_backoff=5,
    retry_jitter=False,
)
def send_ticket_created_email(ticket_id):

    ticket = Ticket.objects.select_related(
        "created_by"
    ).get(id=ticket_id)

    recipient = ticket.created_by.email

    if not recipient:
        return "Skipped: customer has no email"

    send_mail(
        subject=f"Ticket #{ticket.id} created",
        message=(
            f"Hello {ticket.created_by.username},\n\n"
            f"Your ticket has been created successfully.\n"
            f"Ticket ID: {ticket.id}\n"
            f"Title: {ticket.title}\n"
            f"Status: {ticket.status}\n\n"
            "Thank you,\n"
            "OpsDesk Support Team"
        ),
        from_email=None,
        recipient_list=[recipient],
        fail_silently=False
    )

    return f"Confirmation sent for ticket #{ticket.id}"

@shared_task(
    autoretry_for=(
        SMTPServerDisconnected,
        SMTPConnectError,
        ConnectionError,
        TimeoutError,
    ),
    retry_kwargs={"max_retries": 3},
    retry_backoff=5,
    retry_jitter=False,
)
def send_ticket_assigned_email(ticket_id, agent_id):

    from django.contrib.auth import get_user_model

    User = get_user_model()

    ticket = Ticket.objects.get(id=ticket_id)

    agent = User.objects.get(id=agent_id)

    if not agent.email:
        return "Skipped: agent has no email"

    send_mail(
        subject=f"New ticket assigned: #{ticket.id}",
        message=(
            f"Hello {agent.username},\n\n"
            "A new support ticket has been assigned to you.\n"
            f"Ticket ID: {ticket.id}\n"
            f"Title: {ticket.title}\n"
            f"Priority: {ticket.priority}\n\n"
            "Please review the ticket.\n\n"
            "OpsDesk Support Team"
        ),
        from_email=None,
        recipient_list=[agent.email],
        fail_silently=False
    )

    return f"Assignment notification sent for #{ticket.id}"


@shared_task(
    autoretry_for=(
        SMTPServerDisconnected,
        SMTPConnectError,
        ConnectionError,
        TimeoutError,
    ),
    retry_kwargs={"max_retries": 3},
    retry_backoff=5,
    retry_jitter=False,
)
def send_ticket_status_email(
    ticket_id,
    old_status,
    new_status
):

    ticket = Ticket.objects.select_related(
        "created_by"
    ).get(id=ticket_id)

    if not ticket.created_by.email:
        return "Skipped: customer has no email"

    send_mail(
        subject=f"Ticket #{ticket.id} status updated",
        message=(
            f"Hello {ticket.created_by.username},\n\n"
            f"Your ticket #{ticket.id} has been updated.\n"
            f"Title: {ticket.title}\n"
            f"Previous status: {old_status}\n"
            f"New status: {new_status}\n\n"
            "OpsDesk Support Team"
        ),
        from_email=None,
        recipient_list=[ticket.created_by.email],
        fail_silently=False
    )

    return f"Status notification sent for #{ticket.id}"


@shared_task(
    bind=True,
    autoretry_for=(ConnectionError,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=5,
    retry_jitter=False,
)
def test_retry(self):

    print(f"Attempt: {self.request.retries + 1}")

    if self.request.retries < 2:
        raise ConnectionError("Temporary connection failure")

    return "Task completed successfully"