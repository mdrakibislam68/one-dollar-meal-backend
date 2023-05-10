from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from utilities.serializers import EmptySerializer
from .models import FoodsDropdown, RestaurantsDropdown
from .serializers import FoodDropDownSerializer, RestaurantDropDownSerializer


class MegaMenuItemsViewSets(ModelViewSet):
    queryset = []
    serializer_class = EmptySerializer
    permission_classes = [AllowAny]

    def list(self, request):
        foods_items = FoodsDropdown.objects.all()
        serialized_foods_items = FoodDropDownSerializer(foods_items, many=True)
        restaurant_items = RestaurantsDropdown.objects.all()
        serialized_restaurants_items = RestaurantDropDownSerializer(restaurant_items, many=True)
        return Response({
            "food_dropdown_item": serialized_foods_items.data,
            "restaurant_dropdown_item": serialized_restaurants_items.data
        })
