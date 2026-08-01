from django.contrib import admin

from .models import Property, PropertyImage


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ["title", "price", "status", "publish_state", "featured", "city", "created_by", "created_at"]
    list_filter = ["status", "publish_state", "featured", "city", "state"]
    search_fields = ["title", "city", "state", "address"]
    inlines = [PropertyImageInline]


@admin.register(PropertyImage)
class PropertyImageAdmin(admin.ModelAdmin):
    list_display = ["property", "is_primary", "uploaded_at"]
