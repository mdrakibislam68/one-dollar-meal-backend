from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.viewsets import ModelViewSet
from rest_framework.request import Request
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from foods.models import Food
from ratings.models import FoodRating
from ratings.serializers import FoodRatingSerializer, FoodRatingCreateSerializer, RestaurantRatingSerializer, \
    RestaurantRatingCreateSerializer
from restaurants.models import Restaurant
from utilities.paginations import StandardResultsSetPagination
from utilities.serializers import EmptySerializer


class RatingViewSet(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()

    def get_queryset(self):
        return FoodRating.objects.all()

    def get_serializer_class(self):
        if self.action == "food_rating_create":
            return FoodRatingCreateSerializer
        if self.action == "food_rating":
            return FoodRatingSerializer
        if self.action == "restaurant_rating":
            return RestaurantRatingSerializer
        if self.action == "restaurant_rating_create":
            return RestaurantRatingCreateSerializer
        return EmptySerializer

    def get_permissions(self):
        if self.action in ['food_rating', ]:
            self.permission_classes = [AllowAny, ]
        elif self.action == 'destroy':
            self.permission_classes = [IsAdminUser]
        return super(self.__class__, self).get_permissions()


    def list(self, request):
        return Response([
            'Rating API endpoints',
            {
                "Food ratings": f"{request.build_absolute_uri()}food_ratings/<food_id>",
                "Food ratings create": f"{request.build_absolute_uri()}food_ratings/<food_id>/create",
                "Restaurant ratings": f"{request.build_absolute_uri()}restaurant_ratings/<restaurant_id>",
                "Restaurant ratings create": f"{request.build_absolute_uri()}restaurant_ratings/<restaurant_id>/create",
            }
        ])

    @action(detail=False, methods=['GET'], name='Food rating list', url_path='food_ratings/(?P<food_id>[^/.]+)')
    def food_rating(self, request, pk=None, food_id=None):
        food = get_object_or_404(Food, pk=food_id)
        ratings = food.foodrating_set.all()
        ratings_page = self.custom_pagination.paginate_queryset(ratings, request)
        serializer = self.get_serializer(ratings_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['POST'], name='Food rating create',
            url_path='food_ratings/(?P<food_id>[^/.]+)/create')
    def food_rating_create(self, request, pk=None, food_id=None):
        food = get_object_or_404(Food, pk=food_id)
        user = self.request.user
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(food=food, user=user)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Restaurant rating list',
            url_path='restaurant_ratings/(?P<restaurant_id>[^/.]+)')
    def restaurant_rating(self, request, pk=None, restaurant_id=None):
        restaurant = get_object_or_404(Restaurant, pk=restaurant_id)
        ratings = restaurant.restaurantrating_set.all()
        ratings_page = self.custom_pagination.paginate_queryset(ratings, request)
        serializer = self.get_serializer(ratings_page, many=True)
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['POST'], name='Restaurant rating create',
            url_path='restaurant_ratings/(?P<restaurant_id>[^/.]+)/create')
    def restaurant_rating_create(self, request, pk=None, restaurant_id=None):
        restaurant = get_object_or_404(Restaurant, pk=restaurant_id)
        user = self.request.user
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(restaurant=restaurant, user=user)
        return Response(serializer.data)
