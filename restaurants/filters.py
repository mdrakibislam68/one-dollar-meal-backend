from django_filters import rest_framework as filters
from .models import Restaurant


class RestaurantFilter(filters.FilterSet):
    country = filters.BaseInFilter(field_name='country', lookup_expr='in')
    payment_methods = filters.BaseInFilter(field_name='payment_methods', lookup_expr='in')
    food_categories = filters.BaseInFilter(field_name='food_categories', lookup_expr='in')
    restaurant_status = filters.BaseInFilter(field_name='status', label='Restaurant Status')

    class Meta:
        model = Restaurant
        fields = []
