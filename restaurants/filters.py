from django_filters import rest_framework as filters
from .models import Restaurant


class RestaurantFilter(filters.FilterSet):
    country = filters.BaseInFilter(field_name='country', lookup_expr='in')
    city = filters.BaseInFilter(field_name='city', lookup_expr='in')
    payment_methods = filters.BaseInFilter(field_name='payment_methods', lookup_expr='in')
    restaurant_facility = filters.BaseInFilter(field_name='features', label='Restaurant Facility', distinct=True,
                                               lookup_expr='in')
    food_categories = filters.BaseInFilter(field_name='food_categories', lookup_expr='in')
    restaurant_status = filters.BaseInFilter(field_name='status', label='Restaurant Status')
    rating = filters.NumberFilter(field_name='rating', label='Rating', distinct=True)

    class Meta:
        model = Restaurant
        fields = []
