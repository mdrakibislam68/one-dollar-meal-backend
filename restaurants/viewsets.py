from rest_framework.viewsets import ModelViewSet
# from rest_framework.decorators import action
# from rest_framework.response import Response
# from rest_framework import status

from restaurants.models import Restaurant
from restaurants.serializers import RestaurantCreateSerializer, RestaurantSerializer


class RestaurantViewSets(ModelViewSet):
    queryset = Restaurant.objects.filter(is_approved=True)

    def get_serializer_class(self):
        if self.action in ['create']:
            return RestaurantCreateSerializer
        return RestaurantSerializer

