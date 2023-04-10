from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from django.db.models import Count
from rest_framework import status
from django.db.models import Q

from foods.models import Food
from locations.filters import CityFilter
from locations.models import Country, StateOrDivision, City
from locations.serializers import CountrySerializer, CitySerializer, StateOrDivisionSerializer, RegionSerializer, \
    CityOptionSerializer, StateOrDivisionOptionSerializer, CountryOptionSerializer, CityWithRestaurantSerializer
from restaurants.models import Restaurant
from utilities.paginations import StandardResultsSetPagination
from utilities.paginations import CityResultsSetPagination


class LocationViewSet(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()
    city_pagination = CityResultsSetPagination()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    ordering_fields = ['total_rating', 'popular', 'rising', 'updated_at', ]
    filterset_class = None
    search_fields = None

    def get_queryset(self):
        if self.action == 'country_list':
            self.search_fields = ['name']
            return Country.objects.all()
        if self.action == 'city_list':
            self.filterset_class = CityFilter
            self.ordering_fields = None
            return City.objects.select_related('country', 'state_or_division').all().order_by('-total_foods')
        if self.action == 'cities_with_restaurants':
            self.filter_backends = [filters.OrderingFilter]
            self.ordering_fields = ['updated_at', ]
            return City.objects.annotate(num_restaurants=Count('restaurant', filter=Q(restaurant__status='published'))).filter(
                num_restaurants__gt=0).all()
        return City.objects.all() if self.action == '' else Country.objects.all()

    def get_serializer_class(self):
        return CountrySerializer

    http_method_names = ['get']

    def get_permissions(self):
        if self.action in ['country_list', 'country_detail', 'country_city', 'country_state', 'state_city',
                           'state_list', 'region_list', 'city_list', 'rising_city_filter', 'popular_city_filter',
                           'subregion_city_filter', 'country_city_filter', 'state_city_filter', 'price_city_filter',
                           'Popular_city_order', 'rising_city_order', 'Most_Reviewed_city_order', 'city_min_max_prices',
                           'region_country', 'city_total_food_restaurant', 'cities_with_restaurants', ]:
            self.permission_classes = [AllowAny, ]
        return super(self.__class__, self).get_permissions()

    def list(self, request):
        return Response([
            'Auth API endpoints',
            {
                "country_list": f"{request.build_absolute_uri()}country_list/",
                "city_list": f"{request.build_absolute_uri()}city_list/",
                "region_list": f"{request.build_absolute_uri()}region_list/",  # This is mainly subregion list
                # "country_city": f"{request.build_absolute_uri()}country_cities/",
                # "country_state": f"{request.build_absolute_uri()}country_state/",
                # "state_city": f"{request.build_absolute_uri()}states/state_id/cities/",
                "country_city": f"{request.build_absolute_uri()}country_list/<country_id>/cities/",
                "country_state": f"{request.build_absolute_uri()}country_list/<country_id>/states/",
                "region_country": f"{request.build_absolute_uri()}regions/<region_name>/countries",
                "state_city": f"{request.build_absolute_uri()}states/<state_id>/cities/",
                "state_list": f"{request.build_absolute_uri()}states/",
                "rising_city_filter": f"{request.build_absolute_uri()}city_list/?rising=true",
                "popular_city_filter": f"{request.build_absolute_uri()}city_list/?popular=true",
                "subregion_city_filter": f"{request.build_absolute_uri()}city_list/?subregion=<subregion name>",
                "country_city_filter": f"{request.build_absolute_uri()}city_list/?country=<country name>",
                "state_city_filter": f"{request.build_absolute_uri()}city_list/?state=<state id>",
                "price_city_filter": f"{request.build_absolute_uri()}city_list/?price=price_min=<minimum_price>&price_max=<maximum_price>",
                "Popular_city_order": f"{request.build_absolute_uri()}city_list/?ordering=popular",
                "rising_city_order": f"{request.build_absolute_uri()}city_list/?ordering=rising",
                "Most_Reviewed_city_order": f"{request.build_absolute_uri()}city_list/?ordering=-total_rating",
                "city_min_max_prices": f"{request.build_absolute_uri()}cities/<city_id>",
                "city_total_food_restaurant": f"{request.build_absolute_uri()}states/<state_name>/cities/<city_name>/total_foods_restaurants",
                "cities_with_restaurants": f"{request.build_absolute_uri()}cities-with-restaurants",
                "city_total_foods_update": f"{request.build_absolute_uri()}city-country-total-foods-restaurants",  # Ordering added for this api "/?ordering=-updated_at"
            }
        ])

    @action(detail=False, methods=['GET'], name='country list', url_path='country_list')
    def country_list(self, request, pk=None):
        countries = self.filter_queryset(self.get_queryset())
        country_pages = self.custom_pagination.paginate_queryset(countries, request)
        serializer = self.get_serializer(country_pages, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='city list', url_path='city_list', )
    def city_list(self, request, pk=None):
        filter_queryset = self.filter_queryset(self.get_queryset())
        city_pages = self.city_pagination.paginate_queryset(filter_queryset, request)
        serializer = CitySerializer(city_pages, many=True)
        return self.city_pagination.get_paginated_response(serializer.data)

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
        serializer = CityOptionSerializer(cities, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='country and state',
            url_path='country_list/(?P<country_id>[^/.]+)/states')
    def country_state(self, request, pk=None, country_id=None):
        country = get_object_or_404(self.get_queryset(), pk=country_id)
        states = country.stateordivision_set.all()
        serializer = StateOrDivisionOptionSerializer(states, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='state and cities', url_path='states/(?P<state_id>[^/.]+)/cities')
    def state_city(self, request, pk=None, state_id=None):
        state = get_object_or_404(StateOrDivision.objects.all(), pk=state_id)
        cities = state.city_set.all()
        serializer = CityOptionSerializer(cities, many=True)
        return Response(serializer.data)

    # This is mainly subregion Country action
    @action(detail=False, methods=['GET'], name='region and country',
            url_path='regions/(?P<subregion_name>[^/.]+)/countries')
    def region_country(self, request, pk=None, subregion_name=None):
        countries = Country.objects.filter(subregion=subregion_name)
        serializer = CountryOptionSerializer(countries, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='state list', url_path='states')
    def state_list(self, request):
        states = StateOrDivision.objects.all()
        state_pages = self.custom_pagination.paginate_queryset(states, request)
        serializer = StateOrDivisionSerializer(state_pages, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='Region list', url_path='region_list')
    def region_list(self, request, pk=None):
        subregion = Country.objects.exclude(subregion__exact='').values('subregion').distinct().order_by('subregion')
        serializer = RegionSerializer(subregion, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='City min and max price finder ', url_path='cities/(?P<city_id>[^/.]+)')
    def city_min_max_prices(self, request, pk=None, city_id=None):
        city = get_object_or_404(City, pk=city_id)
        prices = city.get_min_and_max__price()
        return Response({'prices': prices})

    # This action is only for finding city  id from restaurant id. (This is only for testing )
    @action(detail=False, methods=['GET'], name='city detail', url_path='restaurant_id/(?P<restaurant_id>[^/.]+)')
    def city_id_finder(self, request, pk=None, restaurant_id=None):
        restaurant = get_object_or_404(Restaurant, pk=restaurant_id)
        id = restaurant.city.id
        city = City.objects.get(pk=id)
        print(city.total_restaurants, city.total_foods)
        return Response(id)

    @action(detail=False, methods=['GET'], name='city detail', url_path='city_id/(?P<city_id>[^/.]+)')
    def city_detail(self, request, pk=None, city_id=None):
        city = get_object_or_404(City, pk=city_id)
        print("name:", city.name, city.total_restaurants, city.total_foods)
        return Response("")

    @action(detail=False, methods=['GET'], name='Total food and restaurant of a city',
            url_path='states/(?P<state_name>[^/.]+)/cities/(?P<city_name>[^/.]+)/total_foods_restaurants')
    def city_total_food_restaurant(self, request, pk=None, city_name=None, state_name=None):
        city = get_object_or_404(City, name=city_name, state_or_division__name=state_name)
        total_foods = city.total_foods
        total_restaurant = city.total_restaurants
        return Response({
            'total_foods': total_foods,
            'total_restaurant': total_restaurant
        })

    @action(detail=False, methods=['get'], url_path='cities-with-restaurants')
    def cities_with_restaurants(self, request):
        # cities = City.objects.annotate(num_restaurants=Count('restaurant', filter=Q(restaurant__status='published'))).filter(num_restaurants__gt=0)
        queryset = self.filter_queryset(self.get_queryset())
        city_pages = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = CityWithRestaurantSerializer(city_pages, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['get'], name='City Country total Foods and Restaurants',
            url_path='city-country-total-foods-restaurants')
    def city_total_foods_update(self, request):
        foods = Food.objects.filter(status='published')
        for food in foods:
            try:
                food.restaurant.city.get_total_food()
                food.restaurant.city.get_total_restaurant()
                food.restaurant.country.get_total_food()
                food.restaurant.country.get_total_restaurant()
            except:
                pass
        return Response({"message": "Total food  of the city is added"})
