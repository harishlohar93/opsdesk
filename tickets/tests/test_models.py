from django.test import TestCase

from accounts.models import User
from tickets.models import Ticket, TicketComment


class TicketModelTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.customer = User.objects.create_user(
            username="test_customer",
            password="TestPassword123"
        )

        cls.ticket = Ticket.objects.create(
            title="Payment failed",
            description="Payment failed while placing an order.",
            created_by=cls.customer
        )

    def test_ticket_default_status(self):

        self.assertEqual(
            self.ticket.status,
            Ticket.Status.OPEN
        )

    def test_ticket_default_priority(self):

        self.assertEqual(
            self.ticket.priority,
            Ticket.Priority.MEDIUM
        )

    def test_ticket_owner(self):

        self.assertEqual(
            self.ticket.created_by,
            self.customer
        )

    def test_ticket_initially_unassigned(self):

        self.assertIsNone(self.ticket.assigned_to)

        self.assertIsNone(self.ticket.team)

    def test_ticket_exists_in_database(self):

        self.assertTrue(
            Ticket.objects.filter(
                id=self.ticket.id
            ).exists()
        )

    def test_reverse_user_relationship(self):

        self.assertIn(
            self.ticket,
            self.customer.created_tickets.all()
        )
class TicketCommentModelTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            username="comment_customer",
            password="TestPassword123"
        )

        cls.ticket = Ticket.objects.create(
            title="Login issue",
            description="Unable to log in to my account.",
            created_by=cls.user
        )

        cls.comment = TicketComment.objects.create(
            ticket=cls.ticket,
            user=cls.user,
            message="Please resolve this issue."
        )

    def test_comment_ticket_relationship(self):

        self.assertEqual(
            self.comment.ticket,
            self.ticket
        )

    def test_reverse_comment_relationship(self):

        self.assertIn(
            self.comment,
            self.ticket.comments.all()
        )

    def test_ticket_deletion_cascades_to_comments(self):

        comment_id = self.comment.id

        self.ticket.delete()

        self.assertFalse(
            TicketComment.objects.filter(
                id=comment_id
            ).exists()
        )        