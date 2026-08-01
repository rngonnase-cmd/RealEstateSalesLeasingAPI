from rest_framework import viewsets

from core.permissions import IsAdminOrReadOnly

from .models import Category
from .serializers import CategorySerializer


class CategoryViewSet(viewsets.ModelViewSet):
    """
    GET /api/categories/        - list categories (public)
    POST /api/categories/       - create category (admin only)
    GET /api/categories/{id}/   - retrieve category (public)
    PUT/PATCH /api/categories/{id}/ - update category (admin only)
    DELETE /api/categories/{id}/    - delete category (admin only)
    """

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "pk"
