from django.urls import path

from .views import ApproveAgentView, PendingAgentsView, RejectAgentView

urlpatterns = [
    path("pending/", PendingAgentsView.as_view(), name="admin-agents-pending"),
    path("<uuid:pk>/approve/", ApproveAgentView.as_view(), name="admin-agent-approve"),
    path("<uuid:pk>/reject/", RejectAgentView.as_view(), name="admin-agent-reject"),
]
