from django.test import TestCase
from django.db import IntegrityError, transaction

from accounts.models import User
from teams.models import Team, TeamMember


class TeamModelTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.agent = User.objects.create_user(
            username="test_agent",
            password="TestPassword123",
            role=User.Role.AGENT
        )

        cls.team = Team.objects.create(
            name="Technical Support"
        )

        cls.membership = TeamMember.objects.create(
            team=cls.team,
            user=cls.agent
        )

    def test_team_membership(self):

        self.assertIn(
            self.agent,
            self.team.members.all()
        )

    def test_duplicate_membership_not_allowed(self):

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                TeamMember.objects.create(
                    team=self.team,
                    user=self.agent
                )