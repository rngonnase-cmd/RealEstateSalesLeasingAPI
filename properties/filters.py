import django_filters

from .models import Property


class PropertyFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    city = django_filters.CharFilter(field_name="city", lookup_expr="iexact")
    state = django_filters.CharFilter(field_name="state", lookup_expr="iexact")
    country = django_filters.CharFilter(field_name="country", lookup_expr="iexact")
    bedrooms = django_filters.NumberFilter(field_name="bedrooms")
    bathrooms = django_filters.NumberFilter(field_name="bathrooms")
    status = django_filters.CharFilter(field_name="status", lookup_expr="iexact")
    category = django_filters.CharFilter(field_name="property_type__slug", lookup_expr="iexact")
    featured = django_filters.BooleanFilter(field_name="featured")

    class Meta:
        model = Property
        fields = [
            "min_price", "max_price", "city", "state", "country",
            "bedrooms", "bathrooms", "status", "category", "featured",
        ]
