from rest_framework import serializers

from properties.serializers import PropertyListSerializer

from .models import Favorite


class FavoriteSerializer(serializers.ModelSerializer):
    property_detail = PropertyListSerializer(source="property", read_only=True)

    class Meta:
        model = Favorite
        fields = ["id", "property", "property_detail", "created_at"]
        read_only_fields = ["id", "created_at"]

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        favorite, _ = Favorite.objects.get_or_create(
            user=validated_data["user"], property=validated_data["property"]
        )
        return favorite
