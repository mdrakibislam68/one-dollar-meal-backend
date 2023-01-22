import django_filters
from django_filters import rest_framework as filters
from django.db import models


from locations.models import City

# class CaseInsensitiveCharFilter(filters.CharFilter):
#     def filter(self, qs, value):
#         if value not in (None, ''):
#             return qs.filter(**{f'{self.field_name}__iexact': value})
#         return qs


class CityFilter(filters.FilterSet):
    popular = filters.BooleanFilter(field_name='popular', label='Popular')
    rising = filters.BooleanFilter(field_name='rising', label='Rising')
    subregion = filters.CharFilter(field_name='country__subregion', distinct=True , label='subregion', lookup_expr='iexact')
    country = filters.BaseInFilter(field_name='country', label='Country')
    state = filters.BaseInFilter(field_name='state_or_division', label='State')
    price = filters.RangeFilter(field_name='restaurant__food__price', distinct=True, label='price')

    class Meta:
        model = City
        fields = []

