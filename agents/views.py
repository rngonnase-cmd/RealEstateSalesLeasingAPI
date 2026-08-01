from django.core.mail import send_mail
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdmin

from .models import AgentProfile
from .serializers import AgentProfileSerializer, AgentRegisterSerializer, AgentRejectSerializer


class AgentRegisterView(generics.CreateAPIView):
    """POST /api/agents/register/ - Apply to become an agent."""

    serializer_class = AgentRegisterSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = serializer.save()
        return Response(AgentProfileSerializer(profile).data, status=status.HTTP_201_CREATED)


class AgentProfileMeView(generics.RetrieveUpdateAPIView):
    """GET/PUT/PATCH /api/agents/me/ - View or update own agent profile."""

    serializer_class = AgentProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.agent_profile


class AgentListView(generics.ListAPIView):
    """GET /api/agents/ - List all approved agents (public)."""

    queryset = AgentProfile.objects.filter(status=AgentProfile.Status.APPROVED)
    serializer_class = AgentProfileSerializer
    permission_classes = [permissions.AllowAny]


class AgentDetailView(generics.RetrieveAPIView):
    queryset = AgentProfile.objects.all()
    serializer_class = AgentProfileSerializer
    permission_classes = [permissions.AllowAny]


class PendingAgentsView(generics.ListAPIView):
    """GET /api/admin/agents/pending/ - Admin: view pending agent applications."""

    queryset = AgentProfile.objects.filter(status=AgentProfile.Status.PENDING)
    serializer_class = AgentProfileSerializer
    permission_classes = [IsAdmin]


class ApproveAgentView(APIView):
    """PATCH /api/admin/agents/{id}/approve/ - Admin: approve an agent."""

    permission_classes = [IsAdmin]

    def patch(self, request, pk):
        profile = generics.get_object_or_404(AgentProfile, pk=pk)
        profile.status = AgentProfile.Status.APPROVED
        profile.is_verified_badge = True
        profile.rejection_reason = ""
        profile.save()
        send_mail(
            subject="Agent Application Approved",
            message="Congratulations! Your agent application has been approved.",
            from_email=None,
            recipient_list=[profile.user.email],
            fail_silently=True,
        )
        return Response(AgentProfileSerializer(profile).data)


class RejectAgentView(APIView):
    """PATCH /api/admin/agents/{id}/reject/ - Admin: reject an agent."""

    permission_classes = [IsAdmin]

    def patch(self, request, pk):
        profile = generics.get_object_or_404(AgentProfile, pk=pk)
        serializer = AgentRejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile.status = AgentProfile.Status.REJECTED
        profile.is_verified_badge = False
        profile.rejection_reason = serializer.validated_data.get("rejection_reason", "")
        profile.save()
        send_mail(
            subject="Agent Application Rejected",
            message=f"Your agent application was rejected. Reason: {profile.rejection_reason}",
            from_email=None,
            recipient_list=[profile.user.email],
            fail_silently=True,
        )
        return Response(AgentProfileSerializer(profile).data)
