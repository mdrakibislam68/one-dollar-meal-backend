from django_filters import rest_framework as filters

from .models import Food


class FoodFilter(filters.FilterSet):
    restaurant = filters.BaseInFilter(field_name='restaurant', lookup_expr='in')
    category = filters.BaseInFilter(field_name='food_category', lookup_expr='in')
    country = filters.BaseInFilter(field_name='restaurant', lookup_expr='country__in')
    payment_system = filters.BaseInFilter(field_name='restaurant', lookup_expr='payment_methods__in')
    parking_facility = filters.BaseInFilter(field_name='restaurant', lookup_expr='features__in')
    internet_connection = filters.BaseInFilter(field_name='restaurant', lookup_expr='features__in')
    emergency_exit = filters.BaseInFilter(field_name='restaurant', lookup_expr='features__in')

    class Meta:
        model = Food
        fields = []
