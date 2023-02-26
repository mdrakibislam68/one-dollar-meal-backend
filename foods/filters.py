from django_filters import rest_framework as filters

from .models import Food


class FoodFilter(filters.FilterSet):
    name = filters.BaseInFilter(field_name='name', label='Name')
    price = filters.RangeFilter(field_name='price', label='Price', distinct=True)
    rating = filters.NumberFilter(field_name='rating', label='Rating', distinct=True)
    restaurant = filters.BaseInFilter(field_name='restaurant', label='Restaurant', lookup_expr='in')
    category = filters.BaseInFilter(field_name='food_category', label='Category', lookup_expr='in')
    country = filters.BaseInFilter(field_name='restaurant', label='Country', lookup_expr='country__in')
    city = filters.BaseInFilter(field_name='restaurant', label='City', lookup_expr='city__in')
    payment_system = filters.BaseInFilter(field_name='restaurant', label='Payment Method', distinct=True,
                                          lookup_expr='payment_methods__in')
    restaurant_facility = filters.BaseInFilter(field_name='restaurant', label='Restaurant Facility', distinct=True,
                                               lookup_expr='features__in')
    food_status = filters.BaseInFilter(field_name='status', label='Food Status')
    # parking_facility = filters.BaseInFilter(field_name='restaurant', label='Parking', lookup_expr='features__in')
    # internet_connection = filters.BaseInFilter(field_name='restaurant', label='Internet', lookup_expr='features__in')
    # emergency_exit = filters.BaseInFilter(field_name='restaurant', label='Emergency Exit', lookup_expr='features__in')

    class Meta:
        model = Food
        fields = []
