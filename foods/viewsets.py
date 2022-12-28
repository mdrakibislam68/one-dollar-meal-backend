from rest_framework.viewsets import ModelViewSet

from foods.models import Food
from foods.serializers import FoodSerializer
from utilities.serializers import EmptySerializer


class FoodsViewSet(ModelViewSet):
    queryset = Food.objects.all()

    def get_serializer_class(self):
        if self.action == 'list':
            return FoodSerializer
        elif self.action == 'create':
            return FoodSerializer
        return EmptySerializer
