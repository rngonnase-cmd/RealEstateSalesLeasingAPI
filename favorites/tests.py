from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User
from agents.models import AgentProfile
from categories.models import Category
from properties.models import Property


class FavoriteTests(APITestCase):
    def setUp(self):
        category = Category.objects.create(name="Land")
        agent_user = User.objects.create_user(
            email="agent@test.com", username="agentx", password="AgentPass123!", role=User.Role.AGENT
        )
        AgentProfile.objects.create(user=agent_user, status=AgentProfile.Status.APPROVED)
        self.property = Property.objects.create(
            title="Plot of Land", description="desc", price=100000, property_type=category,
            address="addr", city="Lagos", state="Lagos", country="Nigeria",
            publish_state=Property.PublishState.PUBLISHED, created_by=agent_user,
        )
        self.user = User.objects.create_user(email="user@test.com", username="user1", password="UserPass123!")

    def authenticate(self, user):
        token = RefreshToken.for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.access_token}")

    def test_requires_authentication(self):
        response = self.client.get(reverse("favorite-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_add_and_list_favorite(self):
        self.authenticate(self.user)
        response = self.client.post(reverse("favorite-list"), {"property": str(self.property.pk)})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response = self.client.get(reverse("favorite-list"))
        self.assertEqual(response.data["count"], 1)

    def test_remove_favorite(self):
        self.authenticate(self.user)
        create = self.client.post(reverse("favorite-list"), {"property": str(self.property.pk)})
        response = self.client.delete(reverse("favorite-detail", args=[create.data["id"]]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
