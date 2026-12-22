from rest_framework.test import APITestCase
from rest_framework import status
from django.core.cache import cache
from accounts.models import User
from tickets.models import Ticket
from teams.models import Team, TeamMember
from tickets.models import TicketComment
from tickets.cache_utils import get_stats_cache_key

class TicketAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.customer = User.objects.create_user(
            username="api_customer",
            password="TestPassword123",
            role=User.Role.CUSTOMER
        )

        cls.ticket = Ticket.objects.create(
            title="Payment failed",
            description="Unable to complete the payment.",
            created_by=cls.customer
        )

    def test_unauthenticated_user_cannot_access_tickets(self):

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
        
    def test_authenticated_customer_can_access_tickets(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )    
        
    def test_customer_receives_correct_ticket_data(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["count"],
            1
        )

        ticket_data = response.data["results"][0]

        self.assertEqual(
            ticket_data["id"],
            self.ticket.id
        )

        self.assertEqual(
            ticket_data["title"],
            "Payment failed"
        )

        self.assertEqual(
            ticket_data["status"],
            Ticket.Status.OPEN
        )        
        
    def test_customer_can_retrieve_own_ticket(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(f"/api/tickets/{self.ticket.id}/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        ticket_data = response.data

        self.assertEqual(
            ticket_data["id"],
            self.ticket.id
        )

        self.assertEqual(
            ticket_data["title"],
            "Payment failed"
        )

        self.assertEqual(
            ticket_data["status"],
            Ticket.Status.OPEN
        )
        
    def test_nonexistent_ticket_returns_404(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get("/api/tickets/9999/")

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        
        )
        
    def test_ticket_priority_in_response(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(f"/api/tickets/{self.ticket.id}/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["priority"],
            Ticket.Priority.MEDIUM
        )
            
    def valid_ticket_data(self):

        return {
            "title": "Unable to access dashboard",
            "description": "The dashboard is not loading after successful login.",
            "priority": "HIGH"
        }
        
    def test_customer_can_create_ticket(self):

        self.client.force_authenticate(
            user=self.customer
        )

        data = self.valid_ticket_data()

        response = self.client.post(
            "/api/tickets/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        ticket = Ticket.objects.get(
            id=response.data["id"]
        )

        self.assertEqual(ticket.title, data["title"])

        self.assertEqual(ticket.priority, "HIGH")

        self.assertEqual(
            ticket.created_by,
            self.customer
        )

        self.assertEqual(
            ticket.status,
            Ticket.Status.OPEN
        )
        
    def test_short_title_is_rejected(self):

        self.client.force_authenticate(
            user=self.customer
        )

        data = self.valid_ticket_data()

        data["title"] = "Hi"

        response = self.client.post(
            "/api/tickets/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("title", response.data)

        self.assertEqual(Ticket.objects.count(), 1)
        
        
    def test_short_description_is_rejected(self):

        self.client.force_authenticate(
            user=self.customer
        )

        data = self.valid_ticket_data()

        data["description"] = "Not working"

        response = self.client.post(
            "/api/tickets/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "description",
            response.data
        )
        
        
    def test_invalid_priority_is_rejected(self):

        self.client.force_authenticate(
            user=self.customer
        )

        data = self.valid_ticket_data()

        data["priority"] = "URGENT"

        response = self.client.post(
            "/api/tickets/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("priority", response.data)
        
        
    def test_critical_ticket_requires_detailed_description(self):

        self.client.force_authenticate(
            user=self.customer
        )

        data = self.valid_ticket_data()

        data["priority"] = "CRITICAL"

        data["description"] = (
            "The dashboard is not working."
        )

        response = self.client.post(
            "/api/tickets/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        
    def test_customer_can_update_own_ticket(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.patch(
            f"/api/tickets/{self.ticket.id}/",
            {
                "title": "Updated payment issue",
                "priority": "HIGH"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.title,
            "Updated payment issue"
        )

        self.assertEqual(
            self.ticket.priority,
            "HIGH"
        )
        
    def test_customer_cannot_manipulate_protected_fields(self):

        self.client.force_authenticate(
            user=self.customer
        )

        other_user = User.objects.create_user(
            username="another_customer"
        )

        data = self.valid_ticket_data()

        data.update({
            "status": "CLOSED",
            "created_by": other_user.id,
            "assigned_to": other_user.id,
            "team": 999999
        })

        response = self.client.post(
            "/api/tickets/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        ticket = Ticket.objects.get(
            id=response.data["id"]
        )

        self.assertEqual(
            ticket.status,
            Ticket.Status.OPEN
        )

        self.assertEqual(
            ticket.created_by,
            self.customer
        )

        self.assertIsNone(ticket.assigned_to)

        self.assertIsNone(ticket.team)
        
    def test_customer_cannot_directly_update_status(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.patch(
            f"/api/tickets/{self.ticket.id}/",
            {
                "title": "Updated payment problem",
                "status": "CLOSED"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.status,
            Ticket.Status.OPEN
        )

        self.assertEqual(
            self.ticket.title,
            "Updated payment problem"
        )
        
    def test_ticket_deletion_is_not_allowed(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.delete(
            f"/api/tickets/{self.ticket.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED
        )

        self.assertTrue(
            Ticket.objects.filter(
                id=self.ticket.id
            ).exists()
        )
        
    def test_create_ticket_missing_title_returns_400(self):

        self.client.force_authenticate(
            user=self.customer
        )

        data = {
            "title": "Valid ticket title",
            "description": "Valid ticket description.",
            "priority": Ticket.Priority.MEDIUM
        }
        data.pop("title")

        response = self.client.post(
            "/api/tickets/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "title",
            response.data
        )

    def test_create_valid_critical_ticket(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.post(
            "/api/tickets/",
            {
                "title": "Production database outage",
                "description": "The primary production database is completely unreachable and all checkout requests are failing.",
                "priority": Ticket.Priority.CRITICAL
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        ticket = Ticket.objects.get(
            id=response.data["id"]
        )

        self.assertEqual(
            ticket.priority,
            Ticket.Priority.CRITICAL
        )

    def test_invalid_partial_update_short_title_returns_400(self):

        self.client.force_authenticate(
            user=self.customer
        )

        original_title = self.ticket.title

        response = self.client.patch(
            f"/api/tickets/{self.ticket.id}/",
            {
                "title": "Hi"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.title,
            original_title
        )

class TicketPermissionAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.customer = User.objects.create_user(
            username="customer_one",
            role=User.Role.CUSTOMER
        )

        cls.other_customer = User.objects.create_user(
            username="customer_two",
            role=User.Role.CUSTOMER
        )

        cls.agent = User.objects.create_user(
            username="support_agent",
            role=User.Role.AGENT
        )

        cls.other_agent = User.objects.create_user(
            username="other_agent",
            role=User.Role.AGENT
        )

        cls.admin = User.objects.create_user(
            username="ops_admin",
            role=User.Role.ADMIN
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
            description="Unable to complete the payment process.",
            created_by=cls.customer
        )

        cls.other_ticket = Ticket.objects.create(
            title="Login problem",
            description="Unable to log in to the application.",
            created_by=cls.other_customer
        )
        
    def assign_test_ticket(self):

        self.ticket.assigned_to = self.agent

        self.ticket.team = self.team

        self.ticket.save(
            update_fields=["assigned_to", "team"]
        )        
    
    def test_customer_cannot_access_other_ticket(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(
            f"/api/tickets/{self.other_ticket.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )    
        
    def test_customer_only_sees_own_tickets(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        ticket_ids = [
            ticket["id"]
            for ticket in response.data["results"]
        ]

        self.assertIn(self.ticket.id, ticket_ids)

        self.assertNotIn(
            self.other_ticket.id,
            ticket_ids
        )    
        
    def test_admin_can_view_all_tickets(self):

        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 2)    
        
    def test_agent_can_access_assigned_ticket(self):

        self.assign_test_ticket()

        self.client.force_authenticate(
            user=self.agent
        )

        response = self.client.get(
            f"/api/tickets/{self.ticket.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )    
        
    def test_admin_can_assign_ticket(self):

        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.post(
            f"/api/tickets/{self.ticket.id}/assign/",
            {
                "agent_id": self.agent.id,
                "team_id": self.team.id
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.assigned_to,
            self.agent
        )

        self.assertEqual(
            self.ticket.team,
            self.team
        )
        
    def test_customer_cannot_assign_ticket(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.post(
            f"/api/tickets/{self.ticket.id}/assign/",
            {
                "agent_id": self.agent.id,
                "team_id": self.team.id
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.ticket.refresh_from_db()

        self.assertIsNone(self.ticket.assigned_to)
        
        
    def test_assignment_requires_team_membership(self):

        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.post(
            f"/api/tickets/{self.ticket.id}/assign/",
            {
                "agent_id": self.other_agent.id,
                "team_id": self.team.id
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.ticket.refresh_from_db()

        self.assertIsNone(self.ticket.assigned_to)
        
        
    def test_assigned_agent_can_start_ticket(self):

        self.assign_test_ticket()

        self.client.force_authenticate(
            user=self.agent
        )

        response = self.client.post(
            f"/api/tickets/{self.ticket.id}/change-status/",
            {
                "status": "IN_PROGRESS"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.status,
            Ticket.Status.IN_PROGRESS
        )
        
    def test_customer_cannot_start_ticket(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.post(
            f"/api/tickets/{self.ticket.id}/change-status/",
            {
                "status": "IN_PROGRESS"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.status,
            Ticket.Status.OPEN
        )
        
    def test_admin_cannot_directly_close_open_ticket(self):

        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.post(
            f"/api/tickets/{self.ticket.id}/change-status/",
            {
                "status": "CLOSED"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.status,
            Ticket.Status.OPEN
        )
        
    def test_complete_ticket_lifecycle(self):

        url = f"/api/tickets/{self.ticket.id}/"

        # Step 1: Admin assigns ticket

        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.post(
            url + "assign/",
            {
                "agent_id": self.agent.id,
                "team_id": self.team.id
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        # Step 2: Agent starts working

        self.client.force_authenticate(
            user=self.agent
        )

        response = self.client.post(
            url + "change-status/",
            {"status": "IN_PROGRESS"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        # Step 3: Agent resolves ticket

        response = self.client.post(
            url + "change-status/",
            {"status": "RESOLVED"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        # Step 4: Customer closes ticket

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.post(
            url + "change-status/",
            {"status": "CLOSED"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        # Step 5: Verify final database state

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.status,
            Ticket.Status.CLOSED
        )

        self.assertEqual(
            self.ticket.assigned_to,
            self.agent
        )

        self.assertEqual(
            self.ticket.team,
            self.team
        )
        
        
    def test_unassigned_agent_cannot_retrieve_ticket(self):

        self.assign_test_ticket()

        self.client.force_authenticate(
            user=self.other_agent
        )

        response = self.client.get(
            f"/api/tickets/{self.ticket.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_customer_cannot_update_other_customer_ticket(self):

        self.client.force_authenticate(
            user=self.customer
        )

        original_title = self.other_ticket.title

        response = self.client.patch(
            f"/api/tickets/{self.other_ticket.id}/",
            {
                "title": "Hacked login problem"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.other_ticket.refresh_from_db()

        self.assertEqual(
            self.other_ticket.title,
            original_title
        )

    def test_assigned_agent_cannot_close_resolved_ticket(self):

        self.assign_test_ticket()

        self.ticket.status = Ticket.Status.RESOLVED
        self.ticket.save(
            update_fields=["status"]
        )

        self.client.force_authenticate(
            user=self.agent
        )

        response = self.client.post(
            f"/api/tickets/{self.ticket.id}/change-status/",
            {
                "status": "CLOSED"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.status,
            Ticket.Status.RESOLVED
        )
class TicketFeatureAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.customer = User.objects.create_user(
            username="feature_customer",
            role=User.Role.CUSTOMER
        )

        cls.other_customer = User.objects.create_user(
            username="feature_other_customer",
            role=User.Role.CUSTOMER
        )

        cls.ticket1 = Ticket.objects.create(
            title="Payment failed",
            description="Unable to complete the payment process.",
            priority="HIGH",
            status="OPEN",
            created_by=cls.customer
        )

        cls.ticket2 = Ticket.objects.create(
            title="Login problem",
            description="Unable to log in to the application.",
            priority="LOW",
            status="RESOLVED",
            created_by=cls.customer
        )

        cls.other_ticket = Ticket.objects.create(
            title="Network problem",
            description="Unable to connect to the network.",
            created_by=cls.other_customer
        )

    def setUp(self):

        cache.clear()

        self.client.force_authenticate(
            user=self.customer
        )
        
        
    def test_filter_tickets_by_status(self):

        response = self.client.get(
            "/api/tickets/",
            {"status": "OPEN"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["id"],
            self.ticket1.id
        )
        
    def test_filter_tickets_by_priority(self):

        response = self.client.get(
            "/api/tickets/",
            {"priority": "LOW"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["id"],
            self.ticket2.id
        )
        
    def test_search_tickets(self):

        response = self.client.get(
            "/api/tickets/",
            {"search": "Payment"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["id"],
            self.ticket1.id
        )
        
    def test_ticket_pagination(self):

        Ticket.objects.bulk_create([
            Ticket(
                title=f"Test ticket {i}",
                description="Description for pagination testing.",
                created_by=self.customer
            )
            for i in range(10)
        ])

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 12)

        self.assertEqual(
            len(response.data["results"]),
            10
        )

        self.assertIsNotNone(response.data["next"])

        self.assertIsNone(response.data["previous"])

        second_page = self.client.get(
            "/api/tickets/",
            {"page": 2}
        )

        self.assertEqual(
            second_page.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(second_page.data["results"]),
            2
        )

        self.assertIsNone(second_page.data["next"])
        
    def test_customer_can_add_comment(self):

        response = self.client.post(
            f"/api/tickets/{self.ticket1.id}/comments/",
            {"message": "Please resolve this issue soon."},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        comment = TicketComment.objects.get(
            id=response.data["id"]
        )

        self.assertEqual(comment.user, self.customer)

        self.assertEqual(comment.ticket, self.ticket1)

        self.assertEqual(
            comment.message,
            "Please resolve this issue soon."
        )    
        
    def test_customer_can_retrieve_comments(self):

        TicketComment.objects.create(
            ticket=self.ticket1,
            user=self.customer,
            message="Any updates on this issue?"
        )

        response = self.client.get(
            f"/api/tickets/{self.ticket1.id}/comments/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["message"],
            "Any updates on this issue?"
        )
        
    def test_empty_comment_is_rejected(self):

        response = self.client.post(
            f"/api/tickets/{self.ticket1.id}/comments/",
            {"message": "   "},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(
            TicketComment.objects.count(),
            0
        )
        
    def test_customer_cannot_comment_on_other_ticket(self):

        response = self.client.post(
            f"/api/tickets/{self.other_ticket.id}/comments/",
            {"message": "Unauthorized comment"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.assertEqual(
            TicketComment.objects.count(),
            0
        )
        
        
    def test_ticket_statistics_are_correct(self):

        response = self.client.get(
            "/api/tickets/stats/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["total"], 2)

        self.assertEqual(response.data["open"], 1)

        self.assertEqual(response.data["resolved"], 1)

        self.assertEqual(response.data["in_progress"], 0)

        self.assertEqual(response.data["closed"], 0)
        
    def test_ticket_statistics_are_cached(self):

        cache_key = get_stats_cache_key(
            self.customer
        )

        self.assertIsNone(cache.get(cache_key))

        response = self.client.get(
            "/api/tickets/stats/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        cached_stats = cache.get(cache_key)

        self.assertIsNotNone(cached_stats)

        self.assertEqual(cached_stats["total"], 2)

        self.assertEqual(cached_stats, response.data)
        
    def test_stats_cache_invalidated_after_ticket_creation(self):

        first_response = self.client.get(
            "/api/tickets/stats/"
        )

        self.assertEqual(
            first_response.data["total"],
            2
        )

        old_cache_key = get_stats_cache_key(
            self.customer
        )

        with self.captureOnCommitCallbacks(execute=True):

            Ticket.objects.create(
                title="New network issue",
                description="Unable to establish network connection.",
                created_by=self.customer
            )

        new_cache_key = get_stats_cache_key(
            self.customer
        )

        self.assertNotEqual(
            old_cache_key,
            new_cache_key
        )

        second_response = self.client.get(
            "/api/tickets/stats/"
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            second_response.data["total"],
            3
        )
        
    def test_combined_filtering_by_status_and_priority(self):

        response = self.client.get(
            "/api/tickets/",
            {
                "status": "OPEN",
                "priority": "HIGH"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["id"],
            self.ticket1.id
        )

    def test_ordering_tickets_by_priority(self):

        response = self.client.get(
            "/api/tickets/",
            {"ordering": "priority"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 2)

        # Alphabetical order: "HIGH" comes before "LOW"
        self.assertEqual(
            response.data["results"][0]["id"],
            self.ticket1.id
        )

        self.assertEqual(
            response.data["results"][1]["id"],
            self.ticket2.id
        )

    def test_stats_cache_isolation_between_users(self):

        customer_response = self.client.get(
            "/api/tickets/stats/"
        )

        self.assertEqual(
            customer_response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            customer_response.data["total"],
            2
        )

        self.client.force_authenticate(
            user=self.other_customer
        )

        other_customer_response = self.client.get(
            "/api/tickets/stats/"
        )

        self.assertEqual(
            other_customer_response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            other_customer_response.data["total"],
            1
        )
