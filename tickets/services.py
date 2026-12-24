from .models import Ticket
from django.db import transaction
from accounts.models import User
from teams.models import Team, TeamMember
from .tasks import send_ticket_assigned_email, send_ticket_status_email
from .notifications import send_user_notification

import logging

logger = logging.getLogger(__name__)

class TicketPermissionDenied(Exception):
    pass


@transaction.atomic
def update_ticket_status(ticket_id, new_status, user):

    ticket = Ticket.objects.select_for_update().get(
        id=ticket_id
    )

    is_admin = user.role == User.Role.ADMIN

    is_assigned_agent = (
        user.role == User.Role.AGENT
        and ticket.assigned_to_id == user.id
    )

    is_owner = ticket.created_by_id == user.id

    if not user.is_authenticated or not user.is_active:
        raise TicketPermissionDenied(
            "Authentication is required."
        )

    if new_status == Ticket.Status.CLOSED:

        if not (is_admin or is_owner):
            raise TicketPermissionDenied(
                "Only the ticket owner or admin can close it."
            )

    elif not (is_admin or is_assigned_agent):

        raise TicketPermissionDenied(
            "Only the assigned agent or admin "
            "can perform this transition."
        )

    validate_status_transition(
        ticket.status,
        new_status
    )

    old_status = ticket.status

    ticket.status = new_status

    ticket.save(
        update_fields=["status", "updated_at"]
    )
    
    transaction.on_commit(
        lambda: logger.info(
            "Ticket status updated: ticket_id=%s, %s -> %s",
            ticket.id,
            old_status,
            new_status
        )
    )
    transaction.on_commit(
        lambda: send_user_notification(
            ticket.created_by_id,
            {
                "type": "ticket_status_updated",
                "ticket_id": ticket.id,
                "old_status": old_status,
                "new_status": new_status,
                "message": (
                    f"Ticket #{ticket.id} status changed "
                    f"from {old_status} to {new_status}."
                )
            }
        )
    )

    transaction.on_commit(
        lambda: send_ticket_status_email.delay(
            ticket.id,
            old_status,
            new_status
        )
    )

    return ticket


ALLOWED_TRANSITIONS = {
    Ticket.Status.OPEN: {
        Ticket.Status.IN_PROGRESS
    },

    Ticket.Status.IN_PROGRESS: {
        Ticket.Status.RESOLVED
    },

    Ticket.Status.RESOLVED: {
        Ticket.Status.CLOSED,
        Ticket.Status.IN_PROGRESS
    },

    Ticket.Status.CLOSED: set(),
}


class InvalidStatusTransition(Exception):
    pass


def validate_status_transition(current_status, new_status):

    allowed = ALLOWED_TRANSITIONS.get(
        current_status,
        set()
    )

    if new_status not in allowed:
        raise InvalidStatusTransition(
            f"Cannot transition from "
            f"{current_status} to {new_status}."
        )
        
class InvalidTicketAssignment(Exception):
    pass


@transaction.atomic
def assign_ticket(ticket_id, agent_id, team_id, user):

    if (
        not user.is_authenticated
        or not user.is_active
        or user.role != User.Role.ADMIN
    ):
        raise TicketPermissionDenied(
            "Only administrators can assign tickets."
        )

    ticket = Ticket.objects.select_for_update().get(
        id=ticket_id
    )

    if ticket.status not in {
        Ticket.Status.OPEN,
        Ticket.Status.IN_PROGRESS
    }:
        raise InvalidTicketAssignment(
            "Only open or in-progress tickets "
            "can be assigned."
        )

    agent = User.objects.filter(
        id=agent_id,
        role=User.Role.AGENT,
        is_active=True
    ).first()

    if agent is None:
        raise InvalidTicketAssignment(
            "The selected user is not an active agent."
        )

    team = Team.objects.filter(id=team_id).first()

    if team is None:
        raise InvalidTicketAssignment(
            "The selected team does not exist."
        )

    membership_exists = TeamMember.objects.filter(
        team=team,
        user=agent
    ).exists()

    if not membership_exists:
        raise InvalidTicketAssignment(
            "The agent does not belong to this team."
        )

    ticket.assigned_to = agent
    ticket.team = team

    ticket.save(
        update_fields=[
            "assigned_to",
            "team",
            "updated_at"
        ]
    )   
    transaction.on_commit(
        lambda: logger.info(
            "Ticket assigned: ticket_id=%s, agent_id=%s",
            ticket.id,
            agent.id
        )
    )
    
    transaction.on_commit(
        lambda: send_user_notification(
            agent.id,
            {
                "type": "ticket_assigned",
                "ticket_id": ticket.id,
                "message": (
                    f"Ticket #{ticket.id} has been assigned to you."
                )
            }
        )
    )
    transaction.on_commit(
        lambda: send_ticket_assigned_email.delay(
            ticket.id,
            agent.id
        )
    )

    return ticket        