from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.serializers import UserSerializer
from core.permissions import IsAdmin
from inquiries.models import Inquiry
from inquiries.serializers import InquirySerializer
from properties.models import Property
from properties.serializers import PropertyDetailSerializer


class AdminUserListView(generics.ListAPIView):
    """GET /api/admin/users/ - Admin: list/manage all users."""

    queryset = User.objects.all().order_by("-created_at")
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]


class AdminUserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PATCH/DELETE /api/admin/users/{id}/ - Admin: manage a single user."""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]


class AdminPropertyListView(generics.ListAPIView):
    """GET /api/admin/properties/ - Admin: view/manage all listings (including drafts)."""

    queryset = Property.objects.all().order_by("-created_at")
    serializer_class = PropertyDetailSerializer
    permission_classes = [IsAdmin]


class AdminSuspendListingView(APIView):
    """PATCH /api/admin/properties/{id}/suspend/ - Admin: suspend (unpublish) a listing."""

    permission_classes = [IsAdmin]

    def patch(self, request, pk):
        prop = generics.get_object_or_404(Property, pk=pk)
        prop.publish_state = Property.PublishState.DRAFT
        prop.is_available = False
        prop.save(update_fields=["publish_state", "is_available"])
        return Response(PropertyDetailSerializer(prop).data)


class AdminFeatureListingView(APIView):
    """PATCH /api/admin/properties/{id}/feature/ - Admin: toggle a listing as featured."""

    permission_classes = [IsAdmin]

    def patch(self, request, pk):
        prop = generics.get_object_or_404(Property, pk=pk)
        prop.featured = not prop.featured
        prop.save(update_fields=["featured"])
        return Response(PropertyDetailSerializer(prop).data)


class AdminInquiryListView(generics.ListAPIView):
    """GET /api/admin/inquiries/ - Admin: view all inquiries/messages."""

    queryset = Inquiry.objects.select_related("property").order_by("-created_at")
    serializer_class = InquirySerializer
    permission_classes = [IsAdmin]
