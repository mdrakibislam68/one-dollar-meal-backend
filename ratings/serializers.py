from rest_framework import serializers
from .models import FoodRating, RestaurantRating


class FoodRatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodRating
        fields = ('ratings', 'comment', 'user')
        read_only_fields = ('user',)
