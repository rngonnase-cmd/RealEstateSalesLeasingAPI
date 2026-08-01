from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

from core.admin_views import (
    AdminFeatureListingView,
    AdminInquiryListView,
    AdminPropertyListView,
    AdminSuspendListingView,
    AdminUserDetailView,
    AdminUserListView,
)
from core.views import AdminAnalyticsView, AgentAnalyticsView

schema_view = get_schema_view(
    openapi.Info(
        title="Real Estate Sales & Leasing Management System API",
        default_version="v1",
        description="Backend RESTful API platform for property sales, leasing, and agent management.",
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path("admin/", admin.site.urls),

    # Auth
    path("api/auth/", include("accounts.urls")),

    # Agents (public + self-service)
    path("api/agents/", include("agents.urls")),

    # Categories
    path("api/categories/", include("categories.urls")),

    # Properties
    path("api/properties/", include("properties.urls")),

    # Favorites
    path("api/favorites/", include("favorites.urls")),

    # Inquiries
    path("api/inquiries/", include("inquiries.urls")),

    # Inspections
    path("api/inspections/", include("inspections.urls")),

    # Reviews
    path("api/reviews/", include("reviews.urls")),

    # Notifications
    path("api/notifications/", include("notifications.urls")),

    # Analytics
    path("api/analytics/agent/", AgentAnalyticsView.as_view(), name="analytics-agent"),
    path("api/analytics/admin/", AdminAnalyticsView.as_view(), name="analytics-admin"),

    # Admin management endpoints
    path("api/admin/agents/", include("agents.admin_urls")),
    path("api/admin/users/", AdminUserListView.as_view(), name="admin-user-list"),
    path("api/admin/users/<uuid:pk>/", AdminUserDetailView.as_view(), name="admin-user-detail"),
    path("api/admin/properties/", AdminPropertyListView.as_view(), name="admin-property-list"),
    path("api/admin/properties/<uuid:pk>/suspend/", AdminSuspendListingView.as_view(), name="admin-property-suspend"),
    path("api/admin/properties/<uuid:pk>/feature/", AdminFeatureListingView.as_view(), name="admin-property-feature"),
    path("api/admin/inquiries/", AdminInquiryListView.as_view(), name="admin-inquiry-list"),

    # API Documentation
    path("swagger.json", schema_view.without_ui(cache_timeout=0), name="schema-json"),
    path("swagger/", schema_view.with_ui("swagger", cache_timeout=0), name="schema-swagger-ui"),
    path("redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="schema-redoc"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
