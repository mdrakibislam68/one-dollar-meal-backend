import re

import pandas as pd
from django.contrib.gis.geos import Point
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

from foods.models import FoodCategory
from foods.serializers import ShortFoodListSerializer
from locations.models import City
from restaurants.filters import RestaurantFilter
from restaurants.models import Restaurant, RestaurantFeature, RestaurantPaymentMethod, RestaurantDraft, \
    DeleteRestaurantDraft
from restaurants.serializers import RestaurantCreateSerializer, RestaurantSerializer, RestaurantFeatureSerializer, \
    RestaurantPaymentMethodSerializer, RestaurantUpdateSerializer, FavoriteRestaurantUpdateSerializer, \
    RestaurantShortSerializer, PopularRestaurantSerializer, RestaurantsImportSerializer, RestaurantsDraftSerializer, \
    RestaurantsDraftListSerializer, RestaurantQuickAddListSerializer, QuickRestaurantCreateSerializer, \
    OwnerRestaurantListSerializer, RestaurantDeleteRequestCreateSerializer, RestaurantDeleteRequestListSerializer
from utilities.paginations import StandardResultsSetPagination
from utilities.serializers import EmptySerializer


class RestaurantViewSets(ModelViewSet):
    pagination_class = StandardResultsSetPagination
    custom_pagination = StandardResultsSetPagination()
    filter_backends = (DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter)
    filterset_class = RestaurantFilter
    ordering_fields = ('rating',)
    lookup_field = 'slug'
    search_fields = ['country__name', 'city__name', 'name']

    def get_serializer_class(self):
        if self.action in ['create']:
            return RestaurantCreateSerializer
        elif self.action == 'quick_restaurant_create':
            return QuickRestaurantCreateSerializer
        elif self.action == 'list':
            return RestaurantShortSerializer
        elif self.action == 'retrieve':
            return RestaurantSerializer
        elif self.action == 'owner_restaurant_list':
            return OwnerRestaurantListSerializer
        elif self.action == 'owner_restaurant_delete_list':
            return RestaurantDeleteRequestListSerializer
        elif self.action in ['update', 'owner_restaurant_detail']:
            return RestaurantUpdateSerializer
        elif self.action == 'create_restaurant_feature':
            return RestaurantFeatureSerializer
        elif self.action == 'extra_payment_method':
            return RestaurantPaymentMethodSerializer
        elif self.action == 'favorite_restaurant_list':
            return RestaurantShortSerializer
        elif self.action == 'add_or_delete_favorite':
            return EmptySerializer
        elif self.action == 'available_foods':
            return ShortFoodListSerializer
        elif self.action == 'import_restaurant':
            return RestaurantsImportSerializer
        elif self.action == 'restaurant_delete_request':
            return RestaurantDeleteRequestCreateSerializer
        return RestaurantSerializer

    def get_queryset(self, **kwargs):
        if self.action in ['list', 'retrieve', 'quick_add_restaurant_list']:
            return Restaurant.objects.filter(status='published')
        elif self.action in ['owner_restaurant_list', 'owner_restaurant_detail']:
            self.search_fields = ['name']
            self.ordering_fields = (
                'name', 'address', 'city__name', 'country__name')
            user = self.request.user
            return Restaurant.objects.filter(user=user)
        elif self.action == 'owner_restaurant_delete_list':
            self.search_fields = ['restaurant__name']
            self.ordering_fields = (
                'restaurant__name', 'restaurant__address', 'restaurant__city__name', 'restaurant__country__name')
            self.filterset_class = None
            user = self.request.user
            return DeleteRestaurantDraft.objects.filter(user=user)
        elif self.action == 'favorite_restaurant_list':
            return Restaurant.objects.filter(favoriterestaurant__user_id=self.request.user.id)
        elif self.action == 'available_foods':
            self.ordering_fields = ('rating', 'price')
            self.search_fields = None
            self.filterset_class = None
            return Restaurant.objects.get(slug=self.kwargs['slug']).food_set.filter(status='published')
        return Restaurant.objects.filter(status='published')

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'restaurant_feature', 'restaurant_payment_method', 'available_foods',
                           'popular_restaurant', 'quick_add_restaurant_list']:
            self.permission_classes = [AllowAny]
        elif self.action in ['destroy']:
            self.permission_classes = [IsAdminUser]
        return super(self.__class__, self).get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)

        # Compress the image if it exists
        instance = serializer.instance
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
        created_restaurant = Restaurant.objects.get(id=serializer.data.get('id'))
        created_restaurant.country.get_total_restaurant()
        created_restaurant.city.get_total_restaurant()
        return Response({'message': 'Restaurant Create Successful. Wait admin approval! '},
                        status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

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

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}
        serializer = RestaurantSerializer(Restaurant.objects.get(id=instance.id), context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            self.perform_destroy(instance)
            instance.city.get_total_restaurant()
            instance.country.get_total_restaurant()
        except Http404:
            pass
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=['GET'], name='Owner Restaurant list', url_path='owner-list')
    def owner_restaurant_list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = self.get_serializer(result_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=True, methods=['GET', 'PUT'], name='Owner Restaurant Details', url_path=r'owner-detail')
    def owner_restaurant_detail(self, request, pk=None, slug=None):
        query = Restaurant.objects.get(slug=slug)
        if request.method == 'GET':
            serializer = RestaurantSerializer(query, context={'request': request})
            return Response(serializer.data, status=status.HTTP_200_OK)
        elif request.method == 'PUT':
            serializer = RestaurantUpdateSerializer(query, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            query = Restaurant.objects.get(slug=slug)
            serializer = RestaurantSerializer(query)
            return Response(serializer.data)
        return Response({'none_field_error': ['No restaurant found!']}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['GET'], name='Favorite Restaurant list', url_path='favorite-list')
    def favorite_restaurant_list(self, request):
        queryset = self.get_queryset()
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = self.get_serializer(result_page, many=True, context={'request': request})
        return self.custom_pagination.get_paginated_response(serializer.data, )

    @action(detail=True, methods=['POST'], name='Add or Remove Favorite', url_path='add-or-remove-favorite')
    def add_or_delete_favorite(self, request, pk=None, slug=None):
        query = Restaurant.objects.get(slug=slug)
        query.add_or_remove_favorites(request.user)
        query = Restaurant.objects.get(slug=slug)
        return Response(FavoriteRestaurantUpdateSerializer(query, context={'request': request}).data)

    @action(detail=True, methods=['GET'], name='Available Foods', url_path='available-foods')
    def available_foods(self, request, pk=None, slug=None):
        queryset = self.filter_queryset(self.get_queryset())
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = self.get_serializer(result_page, many=True, context={'request': request})
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='Restaurant Feature list', url_path='feature')
    def restaurant_feature(self, request):
        queryset = RestaurantFeature.objects.filter(is_approved=True)
        serializer = RestaurantFeatureSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['POST'], name='Extra Feature Create', url_path='extra_feature')
    def create_restaurant_feature(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'New Feature created successfully!'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors)

    @action(detail=False, methods=['GET'], name='Restaurant Payment Method list', url_path='payment-method')
    def restaurant_payment_method(self, request):
        queryset = RestaurantPaymentMethod.objects.filter(is_approved=True)
        serializer = RestaurantPaymentMethodSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['POST'], name='Extra Payment Method Create', url_path='extra-payment-method')
    def extra_payment_method(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'New Payment Method created successfully!'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors)

    @action(detail=False, methods=['GET'], name='Popular Restaurant List', url_path='popular-restaurant')
    def popular_restaurant(self, request):
        queryset = Restaurant.objects.filter(status='published').order_by('-rating')[0:7]
        serializer = PopularRestaurantSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['POST'], name='Quick Restaurant Create', url_path='quick-restaurant-create')
    def quick_restaurant_create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Quick Add Restaurant List', url_path='quick-add-restaurant-list')
    def quick_add_restaurant_list(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = RestaurantQuickAddListSerializer(result_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['POST'], name='Import Restaurant', url_path='import-restaurant')
    def import_restaurant(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            file = serializer.validated_data['file']
            restaurants = pd.read_csv(file)
            for index, row in restaurants.iterrows():
                if type(row['Name']) == str:
                    try:
                        lat = row['Google Map Url'].split('@')[1].split(',')[0]
                        lng = row['Google Map Url'].split('@')[1].split(',')[1]
                    except:
                        lat = ''
                        lng = ''
                    city = row['City'].replace(' ', '-').lower()
                    country_regex = re.compile(r'(?<=\s)\w+')
                    country = country_regex.findall(row['Address'])[-1].lower()

                    category = row['Cuisines'].split(', ') if type(row['Cuisines']) == str else []
                    features = row['Features'].split(', ') if type(row['Features']) == str else []

                    print(lat, lng, city, country, category, features)

                    try:
                        Restaurant.objects.get(name=row['Name'], phone=row['Phone'], website=row['Website'])
                    except Restaurant.DoesNotExist:
                        try:
                            city_query = City.objects.filter(name__iexact=city, country__name__icontains=country)
                            restaurant = Restaurant()
                            restaurant.name = row['Name']
                            restaurant.website = row['Website']
                            restaurant.phone = row['Phone']
                            restaurant.address = row['Address']
                            restaurant.description = row['About']
                            restaurant.email = row['Email']
                            restaurant.opening_time = '10:00 AM'
                            restaurant.closing_time = '10:00 PM'
                            restaurant.is_approved = True
                            restaurant.is_scraped = True
                            restaurant.scraped_url = row['URL']
                            restaurant.user = request.user
                            if lat != '' and lng != '':
                                restaurant.lat = lat
                                restaurant.lng = lng
                                restaurant.point = Point(float(lng), float(lat))
                            if city_query.exists():
                                restaurant.city = city_query.first()
                                restaurant.state = city_query.first().state_or_division
                                restaurant.country = city_query.first().country

                            restaurant.save()

                            for cat in category:
                                category_query, created = FoodCategory.objects.get_or_create(name=cat, is_approved=True)
                                restaurant.food_categories.add(category_query)

                            for feature in features:
                                feature_query, created = RestaurantFeature.objects.get_or_create(name=feature,
                                                                                                 is_approved=True)
                                restaurant.features.add(feature_query)
                            restaurant.save()
                        except Exception as e:
                            print(e)
                            pass

        return Response('ok', status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['GET'], name='Working Days List', url_path='working-days-list')
    def working_days_list(self, request):
        return Response(Restaurant.choices_option_list(Restaurant.WORKING_DAYS_OPTIONS))

    @action(detail=True, methods=['POST'], name='Create Restaurant Delete Request',
            url_path='delete-restaurant')
    def restaurant_delete_request(self, request, slug=None):
        restaurant = get_object_or_404(Restaurant, slug=slug)
        if DeleteRestaurantDraft.objects.filter(restaurant_id=restaurant.id):
            raise ValidationError({"non_field_errors": ["You have already given a request for delete"]})
        else:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(restaurant=restaurant, user=request.user)
            return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Restaurant Delete List', url_path='owner-restaurant-delete-list')
    def owner_restaurant_delete_list(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        result_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = self.get_serializer(result_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)


class RestaurantDraftViewSets(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()
    queryset = []

    def get_serializer_class(self):
        if self.action == 'create_restaurant_draft':
            return RestaurantsDraftSerializer
        elif self.action == 'restaurant_draft_list':
            return RestaurantsDraftListSerializer
        return EmptySerializer

    def get_queryset(self):
        if self.action == 'restaurant_draft_list':
            return RestaurantDraft.objects.filter(is_approved=False, user_id=self.request.user.id)

    def list(self, request):
        return Response([
            'Restaurant Draft API endpoints',
            {
                "Create Restaurant Draft": f"{request.build_absolute_uri()}create-restaurant-draft/<restaurant_id>",
                "Restaurant Draft List": f"{request.build_absolute_uri()}restaurant-draft-list"
            }
        ])

    @action(detail=False, methods=['POST'], name='Create Restaurant Draft',
            url_path='create-restaurant-draft/(?P<restaurant_id>[^/.]+)')
    def create_restaurant_draft(self, request, pk=None, restaurant_id=None):
        try:
            obj = RestaurantDraft.objects.get(restaurant_id=restaurant_id, user_id=request.user.id)
            serializer = self.get_serializer(obj, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        except RestaurantDraft.DoesNotExist:
            restaurant = Restaurant.objects.get(id=restaurant_id)
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(user=request.user, restaurant=restaurant)
            return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Restaurant Draft List', url_path='restaurant-draft-list')
    def restaurant_draft_list(self, request, pk=None):
        result_page = self.custom_pagination.paginate_queryset(self.get_queryset(), request)
        serializer = self.get_serializer(result_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)
