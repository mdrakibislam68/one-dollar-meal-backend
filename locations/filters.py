from django_filters import rest_framework as filters

from locations.models import City


class LocationFilter(filters.FilterSet):
    popular = filters.BooleanFilter(field_name='popular', label='Popular')
    rising = filters.BooleanFilter(field_name='rising', label='Rising')

    class Meta:
        model = City
        fields = []