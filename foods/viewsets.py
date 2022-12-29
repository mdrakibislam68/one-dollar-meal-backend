from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from foods.models import Food, FoodCategory
from foods.serializers import FoodSerializer, FoodCategorySerializer, FoodListSerializer, FoodAttachmentSerializer
from utilities.serializers import EmptySerializer


class FoodsViewSet(ModelViewSet):
    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return FoodListSerializer
        elif self.action in ['create', 'update']:
            return FoodSerializer
        elif self.action == 'add_food_attachment':
            return FoodAttachmentSerializer
        return EmptySerializer

    def get_permissions(self):
        if self.action in ['list']:
            self.permission_classes = [AllowAny, ]
        elif self.action in ['destroy']:
            self.permission_classes = [IsAdminUser, ]
        return super(self.__class__, self).get_permissions()

    def get_queryset(self):
        if self.action in ['list', 'retrieve']:
            return Food.objects.all()

    @action(detail=False, methods=['GET'], name='Foods Category List', url_path='foods-categories-list')
    def food_categories_list(self, request):
        queryset = FoodCategory.objects.filter(is_approved=True)
        serializer = FoodCategorySerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['POST'], name='Create Food Category', url_path='create-food-category')
    def create_food_category(self, request):
        serializer = FoodCategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            # need to set the field "category_for_restaurant" when save
            # need to set the field "category_for_food" when save
            return Response({'message': 'New category created successfully!'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors)

    @action(detail=False, methods=['POST'], name='Add Food Attachment', url_path='add-food-attachment')
    def add_food_attachment(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
