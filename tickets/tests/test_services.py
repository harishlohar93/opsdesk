from unittest.mock import patch

from django.test import SimpleTestCase, TestCase

from accounts.models import User
from teams.models import Team, TeamMember
from tickets.models import Ticket
from tickets.services import (
    InvalidStatusTransition,
    InvalidTicketAssignment,
    TicketPermissionDenied,
    assign_ticket,
    update_ticket_status,
    validate_status_transition,
)


class StatusTransitionTests(SimpleTestCase):

    def test_open_to_in_progress(self):
        result = validate_status_transition(
            Ticket.Status.OPEN,
            Ticket.Status.IN_PROGRESS,
        )
        self.assertIsNone(result)

    def test_in_progress_to_resolved(self):
        result = validate_status_transition(
            Ticket.Status.IN_PROGRESS,
            Ticket.Status.RESOLVED,
        )
        self.assertIsNone(result)

    def test_closed_to_open_is_invalid(self):
        with self.assertRaises(InvalidStatusTransition):
            validate_status_transition(
                Ticket.Status.CLOSED,
                Ticket.Status.OPEN,
            )

    def test_resolved_to_closed(self):
        result = validate_status_transition(
            Ticket.Status.RESOLVED,
            Ticket.Status.CLOSED,
        )
        self.assertIsNone(result)

    def test_resolved_to_in_progress(self):
        result = validate_status_transition(
            Ticket.Status.RESOLVED,
            Ticket.Status.IN_PROGRESS,
        )
        self.assertIsNone(result)

    def test_open_to_closed_is_invalid(self):
        with self.assertRaises(InvalidStatusTransition):
            validate_status_transition(
                Ticket.Status.OPEN,
                Ticket.Status.CLOSED,
            )

    def test_open_to_resolved_is_invalid(self):
        with self.assertRaises(InvalidStatusTransition):
            validate_status_transition(
                Ticket.Status.OPEN,
                Ticket.Status.RESOLVED,
            )

    def test_closed_to_in_progress_is_invalid(self):
        with self.assertRaises(InvalidStatusTransition):
            validate_status_transition(
                Ticket.Status.CLOSED,
                Ticket.Status.IN_PROGRESS,
            )


class TicketServiceTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.customer = User.objects.create_user(
            username="service_customer",
            role=User.Role.CUSTOMER
        )

        cls.agent = User.objects.create_user(
            username="service_agent",
            role=User.Role.AGENT
        )

        cls.admin = User.objects.create_user(
            username="service_admin",
            role=User.Role.ADMIN
        )

        cls.other_agent = User.objects.create_user(
            username="other_agent",
            role=User.Role.AGENT
        )

        cls.team = Team.objects.create(
            name="Technical Support"
        )

        TeamMember.objects.create(
            team=cls.team,
            user=cls.agent
        )

        cls.ticket = Ticket.objects.create(
            title="Payment failed",
            description="Unable to complete payment.",
            created_by=cls.customer
        )

    def assign_test_ticket(self):
        self.ticket.assigned_to = self.agent
        self.ticket.team = self.team
        self.ticket.save(update_fields=["assigned_to", "team"])

    def test_admin_can_assign_ticket(self):
        result = assign_ticket(
            ticket_id=self.ticket.id,
            agent_id=self.agent.id,
            team_id=self.team.id,
            user=self.admin
        )

        self.ticket.refresh_from_db()

        self.assertEqual(self.ticket.assigned_to, self.agent)
        self.assertEqual(self.ticket.team, self.team)
        self.assertEqual(result.id, self.ticket.id)

    def test_customer_cannot_assign_ticket(self):
        with self.assertRaises(TicketPermissionDenied):
            assign_ticket(
                ticket_id=self.ticket.id,
                agent_id=self.agent.id,
                team_id=self.team.id,
                user=self.customer
            )

        self.ticket.refresh_from_db()
        self.assertIsNone(self.ticket.assigned_to)

    def test_agent_cannot_assign_ticket(self):
        with self.assertRaises(TicketPermissionDenied):
            assign_ticket(
                ticket_id=self.ticket.id,
                agent_id=self.agent.id,
                team_id=self.team.id,
                user=self.agent
            )

    def test_agent_must_belong_to_team(self):
        with self.assertRaises(InvalidTicketAssignment):
            assign_ticket(
                ticket_id=self.ticket.id,
                agent_id=self.other_agent.id,
                team_id=self.team.id,
                user=self.admin
            )

    def test_assigned_agent_can_update_status(self):
        self.assign_test_ticket()

        update_ticket_status(
            ticket_id=self.ticket.id,
            new_status=Ticket.Status.IN_PROGRESS,
            user=self.agent
        )

        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.IN_PROGRESS)

    def test_other_agent_cannot_update_status(self):
        self.assign_test_ticket()

        with self.assertRaises(TicketPermissionDenied):
            update_ticket_status(
                ticket_id=self.ticket.id,
                new_status=Ticket.Status.IN_PROGRESS,
                user=self.other_agent
            )

    def test_customer_cannot_start_ticket(self):
        with self.assertRaises(TicketPermissionDenied):
            update_ticket_status(
                ticket_id=self.ticket.id,
                new_status=Ticket.Status.IN_PROGRESS,
                user=self.customer
            )

    def test_customer_can_close_resolved_ticket(self):
        self.ticket.status = Ticket.Status.RESOLVED
        self.ticket.save(update_fields=["status"])

        update_ticket_status(
            ticket_id=self.ticket.id,
            new_status=Ticket.Status.CLOSED,
            user=self.customer
        )

        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.CLOSED)

    def test_assignment_triggers_notifications(self):

        with (
            patch(
                "tickets.services.send_ticket_assigned_email"
            ) as mock_email,

            patch(
                "tickets.services.send_user_notification"
            ) as mock_notification,
        ):

            with self.captureOnCommitCallbacks(execute=True):

                assign_ticket(
                    ticket_id=self.ticket.id,
                    agent_id=self.agent.id,
                    team_id=self.team.id,
                    user=self.admin
                )

            mock_email.delay.assert_called_once_with(
                self.ticket.id,
                self.agent.id
            )

            mock_notification.assert_called_once_with(
                self.agent.id,
                {
                    "type": "ticket_assigned",
                    "ticket_id": self.ticket.id,
                    "message": (
                        f"Ticket #{self.ticket.id} "
                        "has been assigned to you."
                    ),
                }
            )

    def test_failed_assignment_sends_no_notifications(self):

        with (
            patch(
                "tickets.services.send_ticket_assigned_email"
            ) as mock_email,

            patch(
                "tickets.services.send_user_notification"
            ) as mock_notification,
        ):

            with self.captureOnCommitCallbacks(execute=True):

                with self.assertRaises(TicketPermissionDenied):

                    assign_ticket(
                        ticket_id=self.ticket.id,
                        agent_id=self.agent.id,
                        team_id=self.team.id,
                        user=self.customer
                    )

            mock_email.delay.assert_not_called()

            mock_notification.assert_not_called()


    def test_admin_cannot_assign_closed_ticket(self):
        self.ticket.status = Ticket.Status.CLOSED
        self.ticket.save(update_fields=["status"])

        with self.assertRaises(InvalidTicketAssignment):
            assign_ticket(
                ticket_id=self.ticket.id,
                agent_id=self.agent.id,
                team_id=self.team.id,
                user=self.admin
            )

    def test_admin_cannot_change_open_directly_to_closed(self):
        with self.assertRaises(InvalidStatusTransition):
            update_ticket_status(
                ticket_id=self.ticket.id,
                new_status=Ticket.Status.CLOSED,
                user=self.admin
            )

    def test_assigned_agent_cannot_close_resolved_ticket(self):
        self.assign_test_ticket()
        self.ticket.status = Ticket.Status.RESOLVED
        self.ticket.save(update_fields=["status"])

        with self.assertRaises(TicketPermissionDenied):
            update_ticket_status(
                ticket_id=self.ticket.id,
                new_status=Ticket.Status.CLOSED,
                user=self.agent
            )
