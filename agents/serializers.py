from rest_framework import serializers

from accounts.models import User
from accounts.serializers import UserSerializer

from .models import AgentProfile


class AgentRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentProfile
        fields = ["id", "agency_name", "bio", "license_number", "years_of_experience", "profile_picture"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        user = self.context["request"].user
        user.role = User.Role.AGENT
        user.save(update_fields=["role"])
        profile, _ = AgentProfile.objects.update_or_create(
            user=user, defaults=validated_data
        )
        return profile


class AgentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = AgentProfile
        fields = [
            "id", "user", "agency_name", "bio", "license_number",
            "years_of_experience", "profile_picture", "status",
            "is_verified_badge", "rejection_reason", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "status", "is_verified_badge", "created_at", "updated_at"]


class AgentRejectSerializer(serializers.Serializer):
    rejection_reason = serializers.CharField(required=False, allow_blank=True)
