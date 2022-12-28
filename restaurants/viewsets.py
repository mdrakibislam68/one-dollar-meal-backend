from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status

from restaurants.models import Restaurant
from restaurants.serializers import RestaurantCreateSerializer, RestaurantSerializer


class RestaurantViewSets(ModelViewSet):
    queryset = Restaurant.objects.filter(is_approved=True)

    def get_serializer_class(self):
        if self.action in ['create']:
            return RestaurantCreateSerializer
        elif self.action == 'create_restaurant':
            return RestaurantCreateSerializer
        return RestaurantSerializer


    @action(detail=False, methods=['POST'], name='Restaurant Create')
    def create_restaurant(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response('Something went wrong!', status=status.HTTP_400_BAD_REQUEST)