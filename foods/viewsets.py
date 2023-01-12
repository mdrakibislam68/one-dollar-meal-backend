from django.contrib.auth import get_user_model
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from foods.filters import FoodFilter
from foods.models import Food, FoodCategory, MealTimeType, QtyType
from foods.serializers import FoodSerializer, FoodCategorySerializer, FoodListSerializer, FoodAttachmentSerializer, \
    FoodDetailSerializer, ShortFoodListSerializer, AvailableRestaurantFoodsSerializer, FoodFavoriteUpdateSerializer, \
    PopularFoodListSerializer, MealTimeTypeSerializer, QtyTypeSerializer, OwnerFoodListSerializer
from utilities.paginations import StandardResultsSetPagination
from utilities.serializers import EmptySerializer

Account = get_user_model()


class FoodsViewSet(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_class = FoodFilter
    ordering_fields = ['rating', 'price']
    search_fields = ['name', 'price', 'restaurant__country__name']

    def get_serializer_class(self):
        if self.action == 'list':
            return FoodListSerializer
        if self.action == 'retrieve':
            return FoodDetailSerializer
        elif self.action in ['create', 'update']:
            return FoodSerializer
        elif self.action == 'related_food':
            return ShortFoodListSerializer
        elif self.action == 'available_restaurant_foods':
            return AvailableRestaurantFoodsSerializer
        elif self.action == 'add_food_attachment':
            return FoodAttachmentSerializer
        return EmptySerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'related_food', 'available_restaurant_foods']:
            self.permission_classes = [AllowAny, ]
        elif self.action in ['destroy']:
            self.permission_classes = [IsAdminUser, ]
        return super(self.__class__, self).get_permissions()

    def get_queryset(self):
        if self.action in ['list', 'retrieve', 'update', 'add_to_favorite']:
            return Food.objects.all()
        elif self.action == 'related_food':
            category = self.request.query_params.get('category')
            if category:
                return Food.objects.filter(food_category=category)
            return Food.objects.all()
        elif self.action == 'available_restaurant_foods':
            restaurant_id = self.request.data.get('restaurant_id')
            return Food.objects.filter(restaurant=restaurant_id)
        elif self.action == 'get_owner_food_list':
            return Food.objects.filter(restaurant__user_id=self.request.user.id)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        if Food.objects.filter(id=instance.id, restaurant__user=request.user).exists():
            self.perform_update(serializer)
            if getattr(instance, '_prefetched_objects_cache', None):
                instance._prefetched_objects_cache = {}
            serializer = FoodListSerializer(Food.objects.get(id=instance.id))
            return Response(serializer.data)
        return Response({'none_field_error': ['You have no access for update']}, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            self.perform_destroy(instance)
            country = instance.restaurant.country
            country.get_total_food()
            city = instance.restaurant.city
            city.get_total_food()
        except Http404:
            pass
        return Response(status=status.HTTP_204_NO_CONTENT)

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

    @action(detail=True, methods=['POST'], name='Add Food Attachment', url_path='add-food-attachment')
    def add_food_attachment(self, request, pk=None):
        serializer = FoodAttachmentSerializer(data=request.data, context={'request': request, 'pk': pk})
        serializer.is_valid(raise_exception=True)
        serializer.save(food=self.get_object())
        return Response(serializer.data)

    @action(detail=True, methods=['GET'], name='Related Food List', url_path='related-food')
    def related_food(self, request, pk=None):
        result_page = self.custom_pagination.paginate_queryset(self.get_queryset(), request)
        serializer = self.get_serializer(result_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['POST'], name='Available Restaurant Foods List',
            url_path='available-restaurant-foods')
    def available_restaurant_foods(self, request):
        queryset = self.get_queryset()
        serializer = ShortFoodListSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['POST'], name='Add or Remove Favorite Food',
            url_path='add-or-remove-favorite')
    def add_to_favorite(self, request, pk=None):
        query = self.get_object()
        query.add_or_remove_favorite(request.user)
        query = self.get_object()
        return Response(FoodFavoriteUpdateSerializer(query, context={'request': request}).data)

    @action(detail=False, methods=['GET'], name='Desprately Popular Foods List',
            url_path='popular-foods-list')
    def popular_foods(self, request, pk=None):
        query = Food.objects.all()
        return Response(PopularFoodListSerializer(query, many=True, context={'request': request}).data)

    @action(detail=False, methods=['GET'], name='Making Time Type List',
            url_path='making-time-type-list')
    def get_making_time_type(self, request, pk=None):
        return Response(Food.choices_option_list(Food.TIME_TYPE_OPTIONS))

    @action(detail=False, methods=['GET'], name='Meal Time Type List',
            url_path='meal-time-type-list')
    def get_meal_time_type(self, request, pk=None):
        queryset = MealTimeType.objects.all()
        serializer = MealTimeTypeSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Qty Type List', url_path='qty-type-list')
    def get_qty_type(self, request, pk=None):
        queryset = QtyType.objects.all()
        serializer = QtyTypeSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Wish List Foods', url_path='wish-list-foods')
    def get_wishlist_foods(self, request, pk=None):
        queryset = Food.objects.filter(favoritefood__user_id=request.user.id)
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = ShortFoodListSerializer(result_page, many=True, context={'request': request})
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='Owner Food List', url_path='owner-food-list')
    def get_owner_food_list(self, request, pk=None):
        try:
            is_owner = Account.objects.get(email=request.user, has_restaurants=True)
            if is_owner:
                queryset = self.filter_queryset(self.get_queryset())
                result_page = self.custom_pagination.paginate_queryset(queryset, request)
                serializer = OwnerFoodListSerializer(result_page, many=True)
                return self.custom_pagination.get_paginated_response(serializer.data)
        except Account.DoesNotExist:
            return Response({"non_field_errors": ["Sorry you don't have any restaurant and food"]},
                            status=status.HTTP_400_BAD_REQUEST)
