from django.utils import timezone
from rest_framework import serializers

from .models import Inquiry


class InquirySerializer(serializers.ModelSerializer):
    class Meta:
        model = Inquiry
        fields = [
            "id", "property", "user", "name", "email", "phone_number",
            "message", "status", "agent_response", "responded_at", "created_at",
        ]
        read_only_fields = ["id", "user", "status", "agent_response", "responded_at", "created_at"]

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            validated_data["user"] = request.user
        return super().create(validated_data)


class InquiryResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inquiry
        fields = ["agent_response", "status", "responded_at"]
        read_only_fields = ["status", "responded_at"]

    def update(self, instance, validated_data):
        instance.agent_response = validated_data["agent_response"]
        instance.status = Inquiry.Status.RESPONDED
        instance.responded_at = timezone.now()
        instance.save()
        return instance
