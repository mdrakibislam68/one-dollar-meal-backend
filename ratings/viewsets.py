from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet
from rest_framework.request import Request
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from foods.models import Food
from ratings.models import FoodRating
from ratings.serializers import FoodRatingSerializer, FoodRatingCreateSerializer
from utilities.paginations import StandardResultsSetPagination


class RatingViewSet(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()

    def get_queryset(self):
        return FoodRating.objects.all()

    def get_serializer_class(self):
        if self.action == "food_rating_create":
            return FoodRatingCreateSerializer
        return FoodRatingSerializer

    def get_permissions(self):
        if self.action in ['food_rating', ]:
            self.permission_classes = [AllowAny, ]
        return super(self.__class__, self).get_permissions()

    def list(self, request):
        return Response([
            'Rating API endpoints',
            {
                "food ratings": f"{request.build_absolute_uri()}food_ratings/<food_id>",
                "food ratings create": f"{request.build_absolute_uri()}food_ratings/<food_id>/create",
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
