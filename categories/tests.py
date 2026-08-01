from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from categories.models import Category


class CategoryTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(email="admin@test.com", username="admin", password="AdminPass123!")
        self.user = User.objects.create_user(email="user@test.com", username="user1", password="UserPass123!")
        self.category = Category.objects.create(name="Duplex")

    def authenticate(self, user):
        from rest_framework_simplejwt.tokens import RefreshToken
        token = RefreshToken.for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.access_token}")

    def test_list_categories_public(self):
        response = self.client.get(reverse("category-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_category_requires_admin(self):
        self.authenticate(self.user)
        response = self.client.post(reverse("category-list"), {"name": "Warehouse"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_category_as_admin(self):
        self.authenticate(self.admin)
        response = self.client.post(reverse("category-list"), {"name": "Warehouse"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["slug"], "warehouse")

    def test_delete_category_as_admin(self):
        self.authenticate(self.admin)
        response = self.client.delete(reverse("category-detail", args=[self.category.pk]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
