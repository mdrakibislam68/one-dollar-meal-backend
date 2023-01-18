from rest_framework import serializers
from django.contrib.auth import get_user_model

Account = get_user_model()
from .models import FoodRating, RestaurantRating


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ('id', 'avatar', 'first_name', 'last_name',)


class FoodRatingSerializer(serializers.ModelSerializer):
    user = UserSerializer()

    class Meta:
        model = FoodRating
        fields = ('ratings', 'comment', 'user', 'created_at')


class FoodRatingCreateSerializer(serializers.ModelSerializer):
    # user = serializers.CharField(source='user', allow_null=True, read_only=True)

    class Meta:
        model = FoodRating
        fields = ('food_taste', 'item_quantity', 'packaging', 'value_for_money', 'comment')

    def validate(self, attrs):
        try:
            if (attrs['food_taste'] > 5 or attrs['food_taste'] <= 0) or (
                    attrs['item_quantity'] > 5 or attrs['item_quantity'] <= 0) or (
                    attrs['packaging'] > 5 or attrs['packaging'] <= 0) or (
                    attrs['value_for_money'] > 5 or attrs['value_for_money'] <= 0):
                raise Exception("Invalid rating")
        except Exception:
            raise serializers.ValidationError({"rating": "Invalid rating"})
        return attrs


class RestaurantRatingSerializer(serializers.ModelSerializer):
    ratings = serializers.FloatField(source='rating', allow_null=True, read_only=True)
    user = UserSerializer()

    class Meta:
        model = RestaurantRating
        fields = ('ratings', 'comment', 'user', 'created_at')


class RestaurantRatingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantRating
        fields = ('staff_behavior', 'food_test', 'hospitality', 'environment', 'comment')

    def validate(self, attrs):
        try:
            if (attrs['staff_behavior'] > 5 or attrs['staff_behavior'] <= 0) or (
                    attrs['food_test'] > 5 or attrs['food_test'] <= 0) or (
                    attrs['hospitality'] > 5 or attrs['hospitality'] <= 0) or (
                    attrs['environment'] > 5 or attrs['environment'] <= 0):
                raise Exception("Invalid rating")
        except Exception:
            raise serializers.ValidationError({"rating": "Invalid rating"})
        return attrs
