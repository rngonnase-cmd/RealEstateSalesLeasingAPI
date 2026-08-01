from django.urls import path

from .views import InspectionListCreateView, InspectionStatusUpdateView

urlpatterns = [
    path("", InspectionListCreateView.as_view(), name="inspection-list-create"),
    path("<uuid:pk>/status/", InspectionStatusUpdateView.as_view(), name="inspection-status-update"),
]
