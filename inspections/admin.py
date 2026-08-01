from django.contrib import admin

from .models import InspectionBooking


@admin.register(InspectionBooking)
class InspectionBookingAdmin(admin.ModelAdmin):
    list_display = ["property", "user", "scheduled_date", "status"]
    list_filter = ["status"]
