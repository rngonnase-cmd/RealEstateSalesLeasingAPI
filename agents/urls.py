from django.urls import path

from .views import AgentDetailView, AgentListView, AgentProfileMeView, AgentRegisterView

urlpatterns = [
    path("register/", AgentRegisterView.as_view(), name="agent-register"),
    path("me/", AgentProfileMeView.as_view(), name="agent-me"),
    path("", AgentListView.as_view(), name="agent-list"),
    path("<uuid:pk>/", AgentDetailView.as_view(), name="agent-detail"),
]
