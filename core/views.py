from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Sum
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from agents.models import AgentProfile
from core.permissions import IsAdmin, IsApprovedAgent
from inquiries.models import Inquiry
from properties.models import Property

User = get_user_model()


class AgentAnalyticsView(APIView):
    """GET /api/analytics/agent/ - Analytics for the logged in agent."""

    permission_classes = [permissions.IsAuthenticated, IsApprovedAgent]

    def get(self, request):
        properties = Property.objects.filter(created_by=request.user)
        total_listings = properties.count()
        total_views = properties.aggregate(total=Sum("views_count"))["total"] or 0
        total_inquiries = Inquiry.objects.filter(property__created_by=request.user).count()
        conversion_rate = round((total_inquiries / total_views) * 100, 2) if total_views else 0.0

        return Response({
            "total_listings": total_listings,
            "total_views": total_views,
            "total_inquiries": total_inquiries,
            "conversion_rate_percent": conversion_rate,
        })


class AdminAnalyticsView(APIView):
    """GET /api/analytics/admin/ - Platform-wide analytics for admins."""

    permission_classes = [IsAdmin]

    def get(self, request):
        most_viewed = Property.objects.order_by("-views_count")[:5].values("id", "title", "views_count")
        return Response({
            "total_users": User.objects.filter(role=User.Role.USER).count(),
            "total_agents": AgentProfile.objects.count(),
            "total_listings": Property.objects.count(),
            "most_viewed_properties": list(most_viewed),
        })
