from django_filters import rest_framework as filters

from locations.models import City


class CityFilter(filters.FilterSet):
    popular = filters.BooleanFilter(field_name='popular', label='Popular')
    rising = filters.BooleanFilter(field_name='rising', label='Rising')
    subregion = filters.BaseInFilter(field_name='country__subregion', distinct=True , label='subregion')
    country = filters.BaseInFilter(field_name='country', label='Country')
    state = filters.BaseInFilter(field_name='state_or_division', label='State')
    price = filters.RangeFilter(field_name='restaurant__food__price', distinct=True, label='price')

    class Meta:
        model = City
        fields = []