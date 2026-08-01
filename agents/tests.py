from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User
from agents.models import AgentProfile


class AgentTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(email="admin@test.com", username="admin", password="AdminPass123!")
        self.user = User.objects.create_user(email="agent@test.com", username="agentx", password="AgentPass123!")

    def authenticate(self, user):
        token = RefreshToken.for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.access_token}")

    def test_agent_registration(self):
        self.authenticate(self.user)
        response = self.client.post(reverse("agent-register"), {"agency_name": "Test Realty", "years_of_experience": 3})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.user.refresh_from_db()
        self.assertEqual(self.user.role, User.Role.AGENT)
        self.assertEqual(self.user.agent_profile.status, AgentProfile.Status.PENDING)

    def test_pending_agents_admin_only(self):
        self.authenticate(self.user)
        response = self.client.get(reverse("admin-agents-pending"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_approve_agent(self):
        self.authenticate(self.user)
        self.client.post(reverse("agent-register"), {"agency_name": "Test Realty"})
        profile = self.user.agent_profile
        self.authenticate(self.admin)
        response = self.client.patch(reverse("admin-agent-approve", args=[profile.pk]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        profile.refresh_from_db()
        self.assertEqual(profile.status, AgentProfile.Status.APPROVED)
        self.assertTrue(profile.is_verified_badge)

    def test_reject_agent(self):
        self.authenticate(self.user)
        self.client.post(reverse("agent-register"), {"agency_name": "Test Realty"})
        profile = self.user.agent_profile
        self.authenticate(self.admin)
        response = self.client.patch(reverse("admin-agent-reject", args=[profile.pk]), {"rejection_reason": "Incomplete info"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        profile.refresh_from_db()
        self.assertEqual(profile.status, AgentProfile.Status.REJECTED)
