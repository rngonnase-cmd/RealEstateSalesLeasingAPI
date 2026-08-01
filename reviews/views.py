from rest_framework import generics, permissions

from .models import Review
from .serializers import ReviewSerializer


class ReviewListCreateView(generics.ListCreateAPIView):
    """
    POST /api/reviews/ - Rate a property or agent (authenticated users)
    GET  /api/reviews/ - List reviews (public), filterable by ?property= or ?agent=
    """

    serializer_class = ReviewSerializer
    queryset = Review.objects.select_related("user", "property", "agent")

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        qs = super().get_queryset()
        property_id = self.request.query_params.get("property")
        agent_id = self.request.query_params.get("agent")
        if property_id:
            qs = qs.filter(property_id=property_id)
        if agent_id:
            qs = qs.filter(agent_id=agent_id)
        return qs
