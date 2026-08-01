from django.core.mail import send_mail
from rest_framework import generics, permissions, status
from rest_framework.response import Response

from core.permissions import IsOwnerOrAdmin

from .models import Inquiry
from .serializers import InquiryResponseSerializer, InquirySerializer


class InquiryListCreateView(generics.ListCreateAPIView):
    """
    POST /api/inquiries/ - Submit an inquiry about a property (public)
    GET  /api/inquiries/ - List inquiries (agents see their properties' inquiries, admin sees all)
    """

    serializer_class = InquirySerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = Inquiry.objects.select_related("property")
        if user.is_admin:
            return qs
        if user.is_agent:
            return qs.filter(property__created_by=user)
        return qs.filter(user=user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        inquiry = serializer.save()
        send_mail(
            subject="New Property Inquiry",
            message=f"New inquiry received for {inquiry.property.title} from {inquiry.name}.",
            from_email=None,
            recipient_list=[inquiry.property.created_by.email],
            fail_silently=True,
        )
        return Response(InquirySerializer(inquiry).data, status=status.HTTP_201_CREATED)


class InquiryDetailView(generics.RetrieveAPIView):
    """GET /api/inquiries/{id}/ - Retrieve a single inquiry."""

    serializer_class = InquirySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Inquiry.objects.select_related("property")
        if user.is_admin:
            return qs
        if user.is_agent:
            return qs.filter(property__created_by=user)
        return qs.filter(user=user)


class InquiryRespondView(generics.UpdateAPIView):
    """PATCH /api/inquiries/{id}/respond/ - Agent responds to an inquiry."""

    serializer_class = InquiryResponseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Inquiry.objects.filter(property__created_by=self.request.user)
