from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory
from rest_framework.viewsets import ModelViewSet

from blogs.viewsets import BlogViewset
from foods.viewsets import FoodsViewSet
from locations.viewsets import LocationViewSet
from restaurants.viewsets import RestaurantViewSets
from utilities.serializers import EmptySerializer


class SSRPageViewSet(ModelViewSet):
    queryset = []
    serializer_class = EmptySerializer
    permission_classes = [AllowAny]

    def list(self, request):
        return Response([
            'SSR Pages API endpoints',
            {
                "home_page": f"{request.build_absolute_uri()}feed/",
            }
        ])

    @action(detail=False, methods=['GET'], name='Home Page', url_path='feed')
    def home_page_data(self, request):
        factory = APIRequestFactory()
        city_request = factory.get('/city_list/', {'page': '1', 'page_size': '12'})
        city_list = LocationViewSet.as_view({'get': 'city_list'})(city_request).data

        meal_time_type_list = FoodsViewSet.as_view({'get': 'get_meal_time_type'})(request._request).data
        popular_foods_list = FoodsViewSet.as_view({'get': 'popular_foods'})(request._request).data
        popular_restaurant = RestaurantViewSets.as_view({'get': 'popular_restaurant'})(request._request).data
        blogs = BlogViewset.as_view({'get': 'list'})(request._request).data

        return Response({'city_list': city_list,
                         'meal_time_type_list': meal_time_type_list,
                         'popular_foods_list': popular_foods_list,
                         'popular_restaurant': popular_restaurant,
                         'blogs': blogs
                         })
