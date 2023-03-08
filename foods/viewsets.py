from django.contrib.auth import get_user_model
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from PIL import Image
import io

from foods.filters import FoodFilter
from foods.models import Food, FoodCategory, MealTimeType, QtyType, FoodNutrition, FoodAttachment, \
    FoodAndFoodNutrition, FoodDraft, DeleteFoodDraft
from foods.serializers import FoodSerializer, FoodCategorySerializer, FoodListSerializer, FoodAttachmentSerializer, \
    FoodDetailSerializer, ShortFoodListSerializer, FoodFavoriteUpdateSerializer, \
    PopularFoodListSerializer, MealTimeTypeSerializer, QtyTypeSerializer, OwnerFoodListSerializer, \
    FoodNutritionSerializer, FoodDraftSerializer, FoodDraftListSerializer, FoodTastedUpdateSerializer, \
    QuickAddFoodListSerializer, QuickFoodCreateSerializer, FoodDeleteRequestCreateSerializer, \
    FoodDeleteRequestListSerializer
from utilities.paginations import StandardResultsSetPagination
from utilities.serializers import EmptySerializer

Account = get_user_model()


class FoodsViewSet(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_class = FoodFilter
    lookup_field = 'slug'
    ordering_fields = ['rating', 'price']
    search_fields = ['name', 'foodandmealtimetype__mealtimetype__name', 'restaurant__country__name',
                     'restaurant__city__name']

    def get_serializer_class(self):
        if self.action == 'list':
            return FoodListSerializer
        if self.action == 'retrieve':
            return FoodDetailSerializer
        elif self.action in ['create', 'update']:
            return FoodSerializer
        elif self.action == 'related_food':
            return ShortFoodListSerializer
        elif self.action == 'add_food_attachment':
            return FoodAttachmentSerializer
        elif self.action == 'create_quick_food':
            return QuickFoodCreateSerializer
        elif self.action == 'food_delete_request':
            return FoodDeleteRequestCreateSerializer
        elif self.action == 'owner_food_delete_list':
            return FoodDeleteRequestListSerializer
        return EmptySerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'related_food', 'food_categories_list', 'get_meal_time_type',
                           'popular_foods', 'quick_add_food_list']:
            self.permission_classes = [AllowAny, ]
        elif self.action in ['destroy']:
            self.permission_classes = [IsAdminUser, ]
        return super(self.__class__, self).get_permissions()

    def get_queryset(self):
        if self.action in ['list', 'quick_add_food_list']:
            return Food.objects.filter(status='published')
        elif self.action in ['retrieve', 'update', 'add_to_favorite']:
            return Food.objects.all()
        elif self.action == 'get_owner_food_list':
            self.ordering_fields = ['name', 'created_at', 'qty', 'making_time']
            self.search_fields = ['name']
            return Food.objects.filter(restaurant__user_id=self.request.user.id)
        elif self.action == 'get_wishlist_foods':
            return Food.objects.filter(favoritefood__user_id=self.request.user.id)
        elif self.action == 'get_tasted_foods':
            return Food.objects.filter(tastedfood__user_id=self.request.user.id)
        elif self.action == 'owner_food_delete_list':
            self.ordering_fields = ['food__name', 'food__created_at', 'food__qty', 'food__making_time']
            self.search_fields = ['food__name']
            self.filterset_class = None
            user = self.request.user
            return DeleteFoodDraft.objects.filter(user=user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        instance = serializer.instance

        # Compress the image if it exists
        if instance.feature_image:
            img = Image.open(instance.feature_image.path)
            output = io.BytesIO()

            if img.mode in ("RGBA", "P"):
                img.save(output, format='PNG', optimize=True, compress_level=9)
            else:
                img.save(output, format='JPEG', quality=60)

            output.seek(0)
            with open(instance.feature_image.path, 'wb') as f:
                f.write(output.read())
                f.close()

        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        instance = serializer.instance

        # Compress the image if it exists
        if instance.feature_image:
            img = Image.open(instance.feature_image.path)
            output = io.BytesIO()

            if img.mode in ("RGBA", "P"):
                img.save(output, format='PNG', optimize=True, compress_level=9)
            else:
                img.save(output, format='JPEG', quality=60)

            output.seek(0)
            with open(instance.feature_image.path, 'wb') as f:
                f.write(output.read())
                f.close()

        if getattr(instance, '_prefetched_objects_cache', None):
            # If 'prefetch_related' has been applied to a queryset,
            # we need to invalidate the prefetch cache on the instance.
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)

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
    def add_food_attachment(self, request, pk=None, slug=None):
        food = Food.objects.get(slug=slug)
        serializer = FoodAttachmentSerializer(data=request.data, context={'request': request, 'slug': slug})
        # serializer.is_valid(raise_exception=True)
        # serializer.save(food=food)
        # return Response(serializer.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(food=food)

        instance = serializer.instance

        # Compress the image if it exists
        if instance.image:
            img = Image.open(instance.image.path)
            output = io.BytesIO()

            if img.mode in ("RGBA", "P"):
                img.save(output, format='PNG', optimize=True, compress_level=9)
            else:
                img.save(output, format='JPEG', quality=60)

            output.seek(0)
            with open(instance.image.path, 'wb') as f:
                f.write(output.read())
                f.close()

        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    @action(detail=False, methods=['DELETE'], name='Delete Food Attachment',
            url_path='delete-food-attachment/(?P<attach_id>[^/.]+)')
    def delete_food_attachment(self, request, pk=None, attach_id=None):
        try:
            attachment = FoodAttachment.objects.get(pk=attach_id)
            attachment.delete()
            return Response({'message': 'Successfully deleted'}, status=status.HTTP_200_OK)
        except FoodAttachment.DoesNotExist:
            return Response({'error': 'Object not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['GET'], name='Related Food List', url_path='related-food')
    def related_food(self, request, pk=None, slug=None):
        current_food = Food.objects.get(slug=slug)
        result_page = self.custom_pagination.paginate_queryset(
            Food.objects.filter(status='published', food_category=current_food.food_category).exclude(
                id=current_food.id),
            request)
        serializer = self.get_serializer(result_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=True, methods=['POST'], name='Add or Remove Favorite Food',
            url_path='add-or-remove-favorite')
    def add_to_favorite(self, request, pk=None, slug=None):
        query = Food.objects.get(slug=slug)
        query.add_or_remove_favorite(request.user)
        query = Food.objects.get(slug=slug)
        return Response(FoodFavoriteUpdateSerializer(query, context={'request': request}).data)

    @action(detail=True, methods=['POST'], name='Add or Remove Tasted Food',
            url_path='add-or-remove-tasted')
    def add_to_tasted_food(self, request, pk=None, slug=None):
        query = Food.objects.get(slug=slug)
        query.add_or_remove_tasted_food(request.user)
        query = Food.objects.get(slug=slug)
        return Response(FoodTastedUpdateSerializer(query, context={'request': request}).data)

    @action(detail=False, methods=['GET'], name='Desprately Popular Foods List',
            url_path='popular-foods-list')
    def popular_foods(self, request, pk=None):
        query = Food.objects.filter(status='published').order_by('-rating', 'price')[0:7]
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
        queryset = self.filter_queryset(self.get_queryset())
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = ShortFoodListSerializer(result_page, many=True, context={'request': request})
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='Tasted Foods List', url_path='tasted-foods')
    def get_tasted_foods(self, request, pk=None):
        queryset = self.filter_queryset(self.get_queryset())
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = ShortFoodListSerializer(result_page, many=True, context={'request': request})
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='Owner Food List', url_path='owner-food-list')
    def get_owner_food_list(self, request, pk=None):
        queryset = self.filter_queryset(self.get_queryset())
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = OwnerFoodListSerializer(result_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='Food Nutrition List', url_path='food-nutrition-list')
    def food_nutrition_list(self, request, pk=None):
        queryset = FoodNutrition.objects.filter(is_approved=True)
        serializer = FoodNutritionSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Nutrition Value Type List',
            url_path='nutrition-value-type-list')
    def nutrition_value_type_list(self, request, pk=None):
        return Response(FoodAndFoodNutrition.choices_option_list(FoodAndFoodNutrition.value_type_options))

    @action(detail=False, methods=['POST'], name='Quick Food Create', url_path='create-quick-food')
    def create_quick_food(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Quick Add Food List', url_path='quick-add-food-list')
    def quick_add_food_list(self, request, pk=None):
        queryset = self.filter_queryset(self.get_queryset())
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = QuickAddFoodListSerializer(result_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=True, methods=['POST'], name='Create Food Delete Request',
            url_path='delete-food')
    def food_delete_request(self, request, slug=None):
        food = get_object_or_404(Food, slug=slug)
        if DeleteFoodDraft.objects.filter(food_id=food.id):
            raise ValidationError({"non_field_errors": ["You have already given a request for delete"]})
        else:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(food=food, user=request.user)
            return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Food Delete List', url_path='owner-food-delete-list')
    def owner_food_delete_list(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = self.get_serializer(result_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)


class FoodsDraftViewSet(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()
    queryset = []

    def get_serializer_class(self):
        if self.action == 'create_food_draft':
            return FoodDraftSerializer
        elif self.action == 'food_draft_list':
            return FoodDraftListSerializer
        return EmptySerializer

    def get_queryset(self):
        if self.action == 'food_draft_list':
            return FoodDraft.objects.filter(is_approved=False, user_id=self.request.user.id)

    def list(self, request):
        return Response([
            'Food Draft API endpoints',
            {
                "Create Food Draft": f"{request.build_absolute_uri()}create-food-draft/<food_id>",
                "Food Draft List": f"{request.build_absolute_uri()}food-draft-list"
            }])

    @action(detail=False, methods=['POST'], name='Create Food Draft', url_path='create-food-draft/(?P<food_id>[^/.]+)')
    def create_food_draft(self, request, pk=None, food_id=None):
        try:
            obj = FoodDraft.objects.get(food_id=food_id, user_id=request.user.id)
            serializer = self.get_serializer(obj, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        except FoodDraft.DoesNotExist:
            food = Food.objects.get(id=food_id)
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(user=request.user, food=food)
            return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Food Draft List', url_path='food-draft-list')
    def food_draft_list(self, request, pk=None):
        result_page = self.custom_pagination.paginate_queryset(self.get_queryset(), request)
        serializer = self.get_serializer(result_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)
