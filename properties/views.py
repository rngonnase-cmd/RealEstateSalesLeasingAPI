from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.permissions import IsApprovedAgent, IsOwnerOrAdmin

from .filters import PropertyFilter
from .models import Property, PropertyImage
from .serializers import PropertyDetailSerializer, PropertyImageSerializer, PropertyListSerializer


class PropertyViewSet(viewsets.ModelViewSet):
    """
    GET /api/properties/           - list & search & filter properties (public)
    POST /api/properties/          - create a listing (approved agents only)
    GET /api/properties/{id}/      - retrieve a listing (public)
    PUT/PATCH /api/properties/{id}/ - update a listing (owner agent or admin)
    DELETE /api/properties/{id}/   - delete a listing (owner agent or admin)
    """

    queryset = Property.objects.select_related("property_type", "created_by").prefetch_related("images", "reviews")
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = PropertyFilter
    search_fields = ["title", "description", "city", "state", "country", "address"]
    ordering_fields = ["price", "created_at", "bedrooms", "bathrooms", "square_feet"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return PropertyListSerializer
        return PropertyDetailSerializer

    def get_permissions(self):
        if self.action in ["create"]:
            return [permissions.IsAuthenticated(), IsApprovedAgent()]
        if self.action in ["update", "partial_update", "destroy"]:
            return [permissions.IsAuthenticated(), IsOwnerOrAdmin()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if self.action in ["list", "retrieve"]:
            if not (user.is_authenticated and (user.is_admin or user.is_agent)):
                qs = qs.filter(publish_state=Property.PublishState.PUBLISHED)
            elif user.is_authenticated and user.is_agent and not user.is_admin:
                from django.db.models import Q
                qs = qs.filter(Q(publish_state=Property.PublishState.PUBLISHED) | Q(created_by=user))
        return qs

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        Property.objects.filter(pk=instance.pk).update(views_count=instance.views_count + 1)
        instance.refresh_from_db()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated, IsOwnerOrAdmin])
    def images(self, request, pk=None):
        """POST /api/properties/{id}/images/ - Upload additional images for a listing."""
        prop = self.get_object()
        files = request.FILES.getlist("images")
        created = []
        for f in files:
            img = PropertyImage.objects.create(property=prop, image=f)
            created.append(img)
        return Response(PropertyImageSerializer(created, many=True).data, status=201)
