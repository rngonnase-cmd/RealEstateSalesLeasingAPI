from rest_framework import serializers

from categories.models import Category

from .models import Property, PropertyImage


class PropertyImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyImage
        fields = ["id", "image", "is_primary", "caption", "uploaded_at"]
        read_only_fields = ["id", "uploaded_at"]


class PropertyListSerializer(serializers.ModelSerializer):
    property_type = serializers.SlugRelatedField(slug_field="slug", read_only=True)
    primary_image = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Property
        fields = [
            "id", "title", "slug", "price", "property_type", "status",
            "publish_state", "bedrooms", "bathrooms", "square_feet",
            "city", "state", "country", "featured", "is_available",
            "primary_image", "average_rating", "created_at",
        ]

    def get_primary_image(self, obj):
        image = obj.images.filter(is_primary=True).first() or obj.images.first()
        if image:
            request = self.context.get("request")
            url = image.image.url
            return request.build_absolute_uri(url) if request else url
        return None

    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if not reviews:
            return None
        return round(sum(r.rating for r in reviews) / reviews.count(), 2)


class PropertyDetailSerializer(serializers.ModelSerializer):
    images = PropertyImageSerializer(many=True, read_only=True)
    uploaded_images = serializers.ListField(
        child=serializers.ImageField(), write_only=True, required=False
    )
    property_type = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    property_type_detail = serializers.SlugRelatedField(
        source="property_type", slug_field="name", read_only=True
    )
    created_by = serializers.StringRelatedField(read_only=True)
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Property
        fields = [
            "id", "title", "slug", "description", "price", "property_type",
            "property_type_detail", "status", "publish_state", "bedrooms",
            "bathrooms", "square_feet", "address", "city", "state", "country",
            "latitude", "longitude", "amenities", "featured", "is_available",
            "views_count", "images", "uploaded_images", "created_by",
            "average_rating", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "slug", "views_count", "created_by", "created_at", "updated_at"]

    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if not reviews:
            return None
        return round(sum(r.rating for r in reviews) / reviews.count(), 2)

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_bedrooms(self, value):
        if value < 0:
            raise serializers.ValidationError("Bedrooms cannot be less than 0.")
        return value

    def validate_bathrooms(self, value):
        if value < 0:
            raise serializers.ValidationError("Bathrooms cannot be less than 0.")
        return value

    def create(self, validated_data):
        images = validated_data.pop("uploaded_images", [])
        request = self.context["request"]
        validated_data["created_by"] = request.user
        prop = Property.objects.create(**validated_data)
        for index, image in enumerate(images):
            PropertyImage.objects.create(property=prop, image=image, is_primary=(index == 0))
        return prop

    def update(self, instance, validated_data):
        images = validated_data.pop("uploaded_images", [])
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        for index, image in enumerate(images):
            PropertyImage.objects.create(
                property=instance, image=image, is_primary=(index == 0 and not instance.images.exists())
            )
        return instance
