from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User
from agents.models import AgentProfile
from categories.models import Category
from properties.models import Property


class InquiryTests(APITestCase):
    def setUp(self):
        category = Category.objects.create(name="Office Space")
        self.agent_user = User.objects.create_user(
            email="agent@test.com", username="agentx", password="AgentPass123!", role=User.Role.AGENT
        )
        AgentProfile.objects.create(user=self.agent_user, status=AgentProfile.Status.APPROVED)
        self.property = Property.objects.create(
            title="Office Suite", description="desc", price=500000, property_type=category,
            address="addr", city="Lagos", state="Lagos", country="Nigeria",
            publish_state=Property.PublishState.PUBLISHED, created_by=self.agent_user,
        )

    def authenticate(self, user):
        token = RefreshToken.for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.access_token}")

    def test_public_can_submit_inquiry(self):
        response = self.client.post(reverse("inquiry-list-create"), {
            "property": str(self.property.pk), "name": "Bob", "email": "bob@test.com", "message": "Interested",
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_agent_can_view_own_property_inquiries(self):
        self.client.post(reverse("inquiry-list-create"), {
            "property": str(self.property.pk), "name": "Bob", "email": "bob@test.com", "message": "Interested",
        })
        self.authenticate(self.agent_user)
        response = self.client.get(reverse("inquiry-list-create"))
        self.assertEqual(response.data["count"], 1)

    def test_agent_can_respond_to_inquiry(self):
        create = self.client.post(reverse("inquiry-list-create"), {
            "property": str(self.property.pk), "name": "Bob", "email": "bob@test.com", "message": "Interested",
        })
        self.authenticate(self.agent_user)
        response = self.client.patch(
            reverse("inquiry-respond", args=[create.data["id"]]), {"agent_response": "Yes, still available."}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "responded")
