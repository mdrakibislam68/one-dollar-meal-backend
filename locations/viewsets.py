from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from locations.models import Country, StateOrDivision
from locations.serializers import CountrySerializer, CitySerializer, StateOrDivisionSerializer


class LocationViewSet(ModelViewSet):

    def get_queryset(self):
        return Country.objects.all()

    def get_serializer_class(self):
        return CountrySerializer

    @action(detail=True, methods=['GET'], name='country and cities', url_path='country_cities')
    def country_city(self, request, pk=None):
        country = get_object_or_404(self.get_queryset(), pk=pk)
        cities = country.city_set.all()
        serializer = CitySerializer(cities, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['GET'], name='country and state', url_path='country_state')
    def country_state(self, request, pk=None):
        country = get_object_or_404(self.get_queryset(), pk=pk)
        states = country.stateordivision_set.all()
        serializer = StateOrDivisionSerializer(states, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='state list', url_path='states')
    def state_list(self, request):
        states = StateOrDivision.objects.all()
        serializer = StateOrDivisionSerializer(states, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='state and cities', url_path='states/(?P<state_id>[^/.]+)/cities')
    def state_city(self, request, pk=None, state_id=None):
        state = get_object_or_404(StateOrDivision.objects.all(), pk=state_id)
        cities = state.city_set.all()
        serializer = CitySerializer(cities, many=True)
        return Response(serializer.data)

