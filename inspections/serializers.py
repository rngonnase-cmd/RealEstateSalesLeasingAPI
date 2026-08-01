from rest_framework import serializers

from .models import InspectionBooking


class InspectionBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = InspectionBooking
        fields = ["id", "property", "user", "scheduled_date", "notes", "status", "created_at", "updated_at"]
        read_only_fields = ["id", "user", "status", "created_at", "updated_at"]

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)


class InspectionStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = InspectionBooking
        fields = ["status"]
