from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from foods.models import Food, FoodCategory
from foods.serializers import FoodSerializer, FoodCategorySerializer
from utilities.serializers import EmptySerializer


class FoodsViewSet(ModelViewSet):
    queryset = Food.objects.all()

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve', 'create', 'update', 'partial_update']:
            return FoodSerializer
        return EmptySerializer

    def get_permissions(self):
        if self.action in ['list']:
            self.permission_classes = [AllowAny, ]
        return super(self.__class__, self).get_permissions()

    @action(detail=False, methods=['GET'], name='Foods Category List', url_path='foods-categories-list')
    def food_categories_list(self, request):
        queryset = FoodCategory.objects.filter(is_approved=True)
        serializer = FoodCategorySerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['POST'], name='Create Food Category', url_path='create-food-category')
    def create_food_category(self, request):
        new_category_name = request.data.get('name')
        try:
            existed_category = FoodCategory.objects.get(name=new_category_name)
            if existed_category:
                return Response({'non_field_errors': ['This category is already exist in the list']},
                                status=status.HTTP_400_BAD_REQUEST)
        except FoodCategory.DoesNotExist:
            serializer = FoodCategorySerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                # need to set the field "category_for_restaurant" when save
                # need to set the field "category_for_food" when save
                return Response({'message': 'New category created successfully!'}, status=status.HTTP_201_CREATED)
            return Response(serializer.errors)
