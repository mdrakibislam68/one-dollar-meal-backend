from rest_framework.viewsets import ModelViewSet
from rest_framework.request import Request
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from foods.models import Food
from ratings.models import FoodRating
from ratings.serializers import FoodRatingSerializer


class RatingViewSet(ModelViewSet):

    def get_queryset(self):
        return FoodRating.objects.all()

    def get_serializer_class(self):
        return FoodRatingSerializer

    @action(detail=False, methods=['GET'], name='All food rating list', url_path='food_ratings')
    def food_rating(self, request, pk=None):
        # food = get_object_or_404(Food.objects.all, pk=pk)
        ratings = FoodRating.objects.all()
        serializer = self.get_serializer(ratings, many=True)
        return Response(serializer.data)


