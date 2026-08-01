from django.contrib import admin

from .models import AgentProfile


@admin.register(AgentProfile)
class AgentProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "agency_name", "status", "is_verified_badge", "created_at"]
    list_filter = ["status", "is_verified_badge"]
    search_fields = ["user__email", "agency_name", "license_number"]
