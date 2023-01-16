from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from datetime import datetime, timedelta
from django.db.models import Q

from locations.filters import CityFilter
from locations.models import Country, StateOrDivision, City
from locations.serializers import CountrySerializer, CitySerializer, StateOrDivisionSerializer
from utilities.serializers import EmptySerializer
from utilities.paginations import StandardResultsSetPagination


class LocationViewSet(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = None

    def get_queryset(self):
        if self.action == 'city_list':
            self.filterset_class = CityFilter
            return City.objects.all()
        return Country.objects.all()

    def get_serializer_class(self):
        return CountrySerializer

    http_method_names = ['get']

    def get_permissions(self):
        if self.action in ['country_list', 'country_detail', 'country_city', 'country_state', 'state_city',
                           'state_list', ]:
            self.permission_classes = [AllowAny, ]
        return super(self.__class__, self).get_permissions()

    def list(self, request):
        return Response([
            'Auth API endpoints',
            {
                "country_list": f"{request.build_absolute_uri()}country_list/",
                "city_list": f"{request.build_absolute_uri()}city_list/",
                # "country_city": f"{request.build_absolute_uri()}country_cities/",
                # "country_state": f"{request.build_absolute_uri()}country_state/",
                # "state_city": f"{request.build_absolute_uri()}states/state_id/cities/",
                "country_city": f"{request.build_absolute_uri()}country_list/<country_id>/cities/",
                "country_state": f"{request.build_absolute_uri()}country_list/<country_id>/states/",
                "state_city": f"{request.build_absolute_uri()}states/<state_id>/cities/",
                "state_list": f"{request.build_absolute_uri()}states/",
                "rising_city_filter": f"{request.build_absolute_uri()}city_list/?rising=true",
                "popular_city_filter": f"{request.build_absolute_uri()}city_list/?popular=true",
                "region_city_filter": f"{request.build_absolute_uri()}city_list/?region=<region name>",
                "country_city_filter": f"{request.build_absolute_uri()}city_list/?country=<country name>",
                "state_city_filter": f"{request.build_absolute_uri()}city_list/?state=<state id>",
                "price_city_filter": f"{request.build_absolute_uri()}city_list/?price=price_min=<minimum_price>&price_max=<maximum_price>",
            }
        ])

    @action(detail=False, methods=['GET'], name='country list', url_path='country_list')
    def country_list(self, request, pk=None):
        countries = Country.objects.all()
        country_pages = self.custom_pagination.paginate_queryset(countries, request)
        serializer = self.get_serializer(country_pages, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='city list', url_path='city_list',)
    def city_list(self, request, pk=None):
        filter_queryset = self.filter_queryset(self.get_queryset())
        city_pages = self.custom_pagination.paginate_queryset(filter_queryset, request)
        serializer = CitySerializer(city_pages, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='country detail', url_path='country_list/(?P<country_id>[^/.]+)')
    def country_detail(self, request, pk=None, country_id=None):
        country = get_object_or_404(self.get_queryset(), pk=country_id)
        serializer = self.get_serializer(country)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='country and cities',
            url_path='country_list/(?P<country_id>[^/.]+)/cities')
    def country_city(self, request, pk=None, country_id=None):
        country = get_object_or_404(self.get_queryset(), pk=country_id)
        cities = country.city_set.all()
        city_pages = self.custom_pagination.paginate_queryset(cities, request)
        serializer = CitySerializer(city_pages, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='country and state',
            url_path='country_list/(?P<country_id>[^/.]+)/states')
    def country_state(self, request, pk=None, country_id=None):
        country = get_object_or_404(self.get_queryset(), pk=country_id)
        states = country.stateordivision_set.all()
        state_pages = self.custom_pagination.paginate_queryset(states, request)
        serializer = StateOrDivisionSerializer(state_pages, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    # @action(detail=True, methods=['GET'], name='country and cities', url_path='country_cities')
    # def country_city(self, request, pk=None):
    #     country = get_object_or_404(self.get_queryset(), pk=pk)
    #     cities = country.city_set.all()
    #     serializer = CitySerializer(cities, many=True)
    #     return Response(serializer.data)
    #
    # @action(detail=True, methods=['GET'], name='country and state', url_path='country_state')
    # def country_state(self, request, pk=None):
    #     country = get_object_or_404(self.get_queryset(), pk=pk)
    #     states = country.stateordivision_set.all()
    #     serializer = StateOrDivisionSerializer(states, many=True)
    #     return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='state and cities', url_path='states/(?P<state_id>[^/.]+)/cities')
    def state_city(self, request, pk=None, state_id=None):
        state = get_object_or_404(StateOrDivision.objects.all(), pk=state_id)
        cities = state.city_set.all()
        city_pages = self.custom_pagination.paginate_queryset(cities, request)
        serializer = CitySerializer(city_pages, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='state list', url_path='states')
    def state_list(self, request):
        states = StateOrDivision.objects.all()
        state_pages = self.custom_pagination.paginate_queryset(states, request)
        serializer = StateOrDivisionSerializer(state_pages, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    # @action(detail=False, methods=['GET'], name='popular city list', url_path='popular')
    # def popular_city_list(self, request):
    #     popular_city = City.objects.filter(rating__isnull=False).order_by('-rating')[:100]
    #     serializer = CitySerializer(popular_city, many=True)
    #     for city in popular_city:
    #         city.popular = True
    #         city.save()
    #     print(popular_city)
    #     return Response(serializer.data)

    # @action(detail=False, methods=['GET'], name='rising city list', url_path='rising')
    # def rising_city_list(self, request):
    #     food_ratings = []
    #     now = datetime.now()
    #     print(now)
    # one_month_ago = now - timedelta(days=30)
    # datetime_str = one_month_ago
    # datetime_object = datetime.strptime('datetime_str', "%Y-%m-%d %H:%M:%S.%f")
    # new_format = datetime_object.isoformat() + "Z"
    # print(new_format)
    # cities = City.objects.filter(restaurant__restaurantrating__created_at=one_month_ago)
    # print(cities)
    # serializer = CitySerializer(cities, many=True)

    # for city in cities:
    #     restaurants = city.restaurant_set.filter(Q(created_at__gte=one_month_ago))
    #     print(restaurants)
    #     for food in foods:
    #         total_rating = food_ratings.append(food.rating)
    # for city in popular_city:
    #     city.popular = True
    #     city.save()
    # print(popular_city)
    # return Response(serializer.data)
