from rest_framework import serializers
from .models import FoodRating, RestaurantRating


class FoodRatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodRating
        fields = ('ratings', 'comment', 'user')


class FoodRatingCreateSerializer(serializers.ModelSerializer):
    # user = serializers.CharField(source='user', allow_null=True, read_only=True)

    class Meta:
        model = FoodRating
        fields = ('ratings', 'comment')

    def validate(self, attrs):
        try:
            if attrs['ratings'] > 5:
                raise Exception("Invalid rating")
        except Exception:
            raise serializers.ValidationError({"rating": "Invalid rating"})
        return attrs


class RestaurantRatingSerializer(serializers.ModelSerializer):
    ratings = serializers.FloatField(source='rating', allow_null=True, read_only=True)
    class Meta:
        model = RestaurantRating
        fields = ('ratings', 'comment', 'user')


class RestaurantRatingCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = RestaurantRating
        fields = ('staff_behavior', 'food_test', 'hospitality', 'packaging', 'comment')

    def validate(self, attrs):
        try:
            if (attrs['staff_behavior'] > 5) or (attrs['food_test'] > 5) or (attrs['hospitality'] > 5) or (attrs['packaging'] > 5) :
                raise Exception("Invalid rating")
        except Exception:
            raise serializers.ValidationError({"rating": "Invalid rating"})
        return attrs
