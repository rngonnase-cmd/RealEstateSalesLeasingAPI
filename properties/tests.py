from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User
from agents.models import AgentProfile
from categories.models import Category
from properties.models import Property


class PropertyTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Apartment")
        self.agent_user = User.objects.create_user(
            email="agent@test.com", username="agentx", password="AgentPass123!", role=User.Role.AGENT
        )
        self.agent_profile = AgentProfile.objects.create(
            user=self.agent_user, status=AgentProfile.Status.APPROVED
        )
        self.unapproved_agent = User.objects.create_user(
            email="agent2@test.com", username="agenty", password="AgentPass123!", role=User.Role.AGENT
        )
        AgentProfile.objects.create(user=self.unapproved_agent, status=AgentProfile.Status.PENDING)
        self.regular_user = User.objects.create_user(email="user@test.com", username="user1", password="UserPass123!")

        self.payload = {
            "title": "Nice Duplex",
            "description": "A very nice duplex",
            "price": "2500000.00",
            "property_type": str(self.category.pk),
            "status": "for_sale",
            "publish_state": "published",
            "bedrooms": 4,
            "bathrooms": 3,
            "square_feet": 2000,
            "address": "1 Main St",
            "city": "Lagos",
            "state": "Lagos",
            "country": "Nigeria",
        }

    def authenticate(self, user):
        token = RefreshToken.for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.access_token}")

    def test_only_approved_agent_can_create_property(self):
        self.authenticate(self.unapproved_agent)
        response = self.client.post(reverse("property-list"), self.payload)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_regular_user_cannot_create_property(self):
        self.authenticate(self.regular_user)
        response = self.client.post(reverse("property-list"), self.payload)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_approved_agent_can_create_property(self):
        self.authenticate(self.agent_user)
        response = self.client.post(reverse("property-list"), self.payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Property.objects.count(), 1)

    def test_negative_price_rejected(self):
        self.authenticate(self.agent_user)
        payload = self.payload.copy()
        payload["price"] = "-500"
        response = self.client.post(reverse("property-list"), payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_public_can_list_published_properties(self):
        self.authenticate(self.agent_user)
        self.client.post(reverse("property-list"), self.payload)
        self.client.credentials()
        response = self.client.get(reverse("property-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_draft_not_visible_to_public(self):
        self.authenticate(self.agent_user)
        payload = self.payload.copy()
        payload["publish_state"] = "draft"
        self.client.post(reverse("property-list"), payload)
        self.client.credentials()
        response = self.client.get(reverse("property-list"))
        self.assertEqual(response.data["count"], 0)

    def test_search_and_filter(self):
        self.authenticate(self.agent_user)
        self.client.post(reverse("property-list"), self.payload)
        self.client.credentials()
        response = self.client.get(reverse("property-list"), {"search": "Duplex"})
        self.assertEqual(response.data["count"], 1)
        response = self.client.get(reverse("property-list"), {"min_price": "3000000"})
        self.assertEqual(response.data["count"], 0)

    def test_owner_can_update_own_property(self):
        self.authenticate(self.agent_user)
        create_response = self.client.post(reverse("property-list"), self.payload)
        prop_id = create_response.data["id"]
        response = self.client.patch(reverse("property-detail", args=[prop_id]), {"price": "2600000.00"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_other_agent_cannot_update_property(self):
        self.authenticate(self.agent_user)
        create_response = self.client.post(reverse("property-list"), self.payload)
        prop_id = create_response.data["id"]
        other_agent = User.objects.create_user(
            email="agent3@test.com", username="agentz", password="AgentPass123!", role=User.Role.AGENT
        )
        AgentProfile.objects.create(user=other_agent, status=AgentProfile.Status.APPROVED)
        self.authenticate(other_agent)
        response = self.client.patch(reverse("property-detail", args=[prop_id]), {"price": "1.00"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
