from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.viewsets import ModelViewSet
from rest_framework.request import Request
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError

from foods.models import Food
from locations.models import City, Country
from ratings.models import FoodRating, RestaurantRating
from ratings.serializers import FoodRatingSerializer, FoodRatingCreateSerializer, RestaurantRatingSerializer, \
    RestaurantRatingCreateSerializer, RestaurantReviewCreateSerializer, FoodReviewCreateSerializer
from restaurants.models import Restaurant
from utilities.paginations import StandardResultsSetPagination
from utilities.serializers import EmptySerializer


class RatingViewSet(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()

    def get_queryset(self):
        return FoodRating.objects.all()

    def get_serializer_class(self):
        if self.action in ['food_rating_create', 'food_quick_rating_create']:
            return FoodRatingCreateSerializer
        if self.action == "food_rating":
            return FoodRatingSerializer
        if self.action == "restaurant_rating":
            return RestaurantRatingSerializer
        if self.action in ['restaurant_rating_create', 'restaurant_quick_rating_create']:
            return RestaurantRatingCreateSerializer
        if self.action == 'restaurant_review_reply':
            return RestaurantReviewCreateSerializer
        if self.action == 'food_review_reply':
            return FoodReviewCreateSerializer
        return EmptySerializer

    def get_permissions(self):
        if self.action in ['food_rating', 'restaurant_rating', 'restaurant_rating_ratio', 'food_rating_ratio']:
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
                "Food quick rating create": f"{request.build_absolute_uri()}food_quick_ratings/<food_id>/create",
                "Restaurant ratings": f"{request.build_absolute_uri()}restaurant_ratings/<restaurant_id>",
                "Restaurant ratings create": f"{request.build_absolute_uri()}restaurant_ratings/<restaurant_id>/create",
                "Restaurant quick ratings create": f"{request.build_absolute_uri()}restaurant_quick_ratings/<restaurant_id>/create",
                "City rating": f"{request.build_absolute_uri()}city_rating/<city_id>/",
                "Food rating ratio": f"{request.build_absolute_uri()}food_ratings/<food_id>/food_rating_ratio",
                "Restaurant rating ratio": f"{request.build_absolute_uri()}restaurant_ratings/<restaurant_id>/restaurant_rating_ratio",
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
        if food.foodrating_set.filter(user=user):
            raise ValidationError({"non_field_errors": ["You have already given a rating here"]})
        else:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(food=food, user=user)
            food.calculate_rating()
            return Response(serializer.data)

    @action(detail=False, methods=['POST'], name='Food Quick rating create',
            url_path='food_quick_ratings/(?P<food_id>[^/.]+)/create')
    def food_quick_rating_create(self, request, pk=None, food_id=None):
        food = get_object_or_404(Food, pk=food_id)
        user = self.request.user
        if food.foodrating_set.filter(user=user):
            raise ValidationError({"non_field_errors": ["You have already given a rating here"]})
        else:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(food=food, user=user)
            # food.calculate_rating()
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
        city = restaurant.city
        country = city.country
        user = self.request.user
        if restaurant.restaurantrating_set.filter(user=user):
            raise ValidationError({"non_field_errors": ["You have already given a rating here"]})
        else:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(restaurant=restaurant, user=user)
            city.calculate_rating()
            country.country_rating()
            restaurant.calculate_rating()
            return Response(serializer.data)

    @action(detail=False, methods=['POST'], name='Restaurant quick rating create',
            url_path='restaurant_quick_ratings/(?P<restaurant_id>[^/.]+)/create')
    def restaurant_quick_rating_create(self, request, pk=None, restaurant_id=None):
        restaurant = get_object_or_404(Restaurant, pk=restaurant_id)
        city = restaurant.city
        country = city.country
        user = self.request.user
        if restaurant.restaurantrating_set.filter(user=user):
            raise ValidationError({"non_field_errors": ["You have already given a rating here"]})
        else:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(restaurant=restaurant, user=user)
            # city.calculate_rating()
            # country.country_rating()
            # restaurant.calculate_rating()
            return Response(serializer.data)

    # @action(detail=False, methods=['GET'], name='City rating list',
    #         url_path='city_ratings/(?P<city_id>[^/.]+)')
    # def city_rating(self, request, pk=None, city_id=None):
    #     all_ratings = []
    #     city = get_object_or_404(City, pk=city_id)
    #     restaurants = city.restaurant_set.all()
    #     for restaurant in restaurants:
    #         ratings = restaurant.restaurantrating_set.all()
    #         for rating in ratings:
    #             all_ratings.append(rating.rating)
    #     try:
    #         city_rating = sum(all_ratings) / len(all_ratings)
    #         return Response({'rating': str(city_rating)})
    #     except Exception as e:
    #         return Response("No Rating available", status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['GET'], name='find city', url_path='city')
    def find_city(self, request, pk=None, food_id=None):
        city = get_object_or_404(City, name='Villerupt')
        country = city.country_id

        return Response({'country': str(country)})

    @action(detail=False, methods=['GET'], name='City rating', url_path='city_rating/(?P<city_id>[^/.]+)')
    def city_rating(self, request, pk=None, city_id=None):
        city = get_object_or_404(City, pk=city_id)
        city_rating = city.rating
        return Response({'city_rating': str(city_rating)})

    @action(detail=False, methods=['GET'], name='Country rating', url_path='country_rating/(?P<country_id>[^/.]+)')
    def country_rating(self, request, pk=None, country_id=None):
        country = get_object_or_404(Country, pk=country_id)
        country_rating = country.rating
        return Response({'country_rating': str(country_rating)})

    @action(detail=False, methods=['GET'], name='Food rating ratio',
            url_path='food_ratings/(?P<food_id>[^/.]+)/food_rating_ratio')
    def food_rating_ratio(self, request, pk=None, food_id=None):
        test = FoodRating.food_rating_ratio(food_id)
        return Response(test)

    @action(detail=False, methods=['GET'], name='Restaurant rating ratio',
            url_path='restaurant_ratings/(?P<restaurant_id>[^/.]+)/restaurant_rating_ratio')
    def restaurant_rating_ratio(self, request, pk=None, restaurant_id=None):
        ratio = RestaurantRating.restaurant_rating_ratio(restaurant_id)
        return Response(ratio)

    @action(detail=False, methods=['GET', 'POST'], name='Restaurant rating reply',
            url_path='restaurant_ratings/(?P<restaurant_rating_id>[^/.]+)/reply')
    def restaurant_review_reply(self, request, pk=None, restaurant_rating_id=None):
        restaurant_rating = get_object_or_404(RestaurantRating, pk=restaurant_rating_id)
        user = request.user
        if user.is_authenticated:
            serializer = self.get_serializer(data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(user=user, restaurant_rating=restaurant_rating)
                return Response(serializer.data)
        else:
            return Response({"non_field_errors": ["Please login First"]})

    @action(detail=False, methods=['GET', 'POST'], name='Food review reply',
            url_path='food_ratings/(?P<food_rating_id>[^/.]+)/reply')
    def food_review_reply(self, request, pk=None, food_rating_id=None):
        food_rating = get_object_or_404(FoodRating, pk=food_rating_id)
        user = request.user
        if user.is_authenticated:
            serializer = self.get_serializer(data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(user=user, food_rating=food_rating)
                return Response(serializer.data)
        else:
            return Response({"non_field_errors": ["Please login First"]})
