from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from foods.models import Food
from foods.serializers import CreateFoodSerializer
from utilities.serializers import EmptySerializer


class FoodsViewSet(ModelViewSet):
    queryset = Food.objects.all()

    def get_serializer_class(self):
        if self.action == 'list':
            return CreateFoodSerializer
        elif self.action == 'create_food':
            return CreateFoodSerializer
        return EmptySerializer

    @action(detail=False, methods=['POST'], name='Create Food', url_path='create-food')
    def create_food(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)

