from rest_framework import generics, permissions

from .models import InspectionBooking
from .serializers import InspectionBookingSerializer, InspectionStatusUpdateSerializer


class InspectionListCreateView(generics.ListCreateAPIView):
    """
    POST /api/inspections/ - Book an inspection appointment (authenticated users)
    GET  /api/inspections/ - List inspections (own bookings, or agent's property bookings, or all for admin)
    """

    serializer_class = InspectionBookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = InspectionBooking.objects.select_related("property", "user")
        if user.is_admin:
            return qs
        if user.is_agent:
            return qs.filter(property__created_by=user)
        return qs.filter(user=user)


class InspectionStatusUpdateView(generics.UpdateAPIView):
    """PATCH /api/inspections/{id}/status/ - Agent approves/rejects/updates inspection status."""

    serializer_class = InspectionStatusUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["patch"]

    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return InspectionBooking.objects.all()
        return InspectionBooking.objects.filter(property__created_by=user)
