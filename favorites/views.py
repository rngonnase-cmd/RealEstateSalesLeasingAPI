from rest_framework import permissions, viewsets

from .models import Favorite
from .serializers import FavoriteSerializer


class FavoriteViewSet(viewsets.ModelViewSet):
    """
    GET /api/favorites/         - list current user's saved properties
    POST /api/favorites/        - save a property
    DELETE /api/favorites/{id}/ - remove a saved property
    """

    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "post", "delete", "head", "options"]

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)
