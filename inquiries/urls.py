from django.urls import path

from .views import InquiryDetailView, InquiryListCreateView, InquiryRespondView

urlpatterns = [
    path("", InquiryListCreateView.as_view(), name="inquiry-list-create"),
    path("<uuid:pk>/", InquiryDetailView.as_view(), name="inquiry-detail"),
    path("<uuid:pk>/respond/", InquiryRespondView.as_view(), name="inquiry-respond"),
]
