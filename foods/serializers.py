from django.contrib.auth import get_user_model
from rest_framework import serializers

from foods.models import Food, FoodCategory, MealTimeType, FoodAttachment
from restaurants.serializers import RestaurantSerializer

Account = get_user_model()


class FoodSerializer(serializers.ModelSerializer):
    class Meta:
        model = Food
        fields = '__all__'

    def validate(self, attrs):
        user = None
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            user = request.user
        restaurant_owner = Account.objects.get(email=user)
        if not restaurant_owner.has_restaurants:
            raise serializers.ValidationError("You have no restaurant for creating new food item")

        return attrs


class MealTimeTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MealTimeType
        fields = "__all__"


class FoodAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodAttachment
        fields = ['id', 'food', 'image']

    def validate(self, attrs):
        user = None
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            user = request.user

        if attrs['food']:
            food = Food.objects.filter(id=attrs['food'].id, restaurant__user=user).exists()
            if not food:
                raise serializers.ValidationError({"non_field_errors": ["You don't have access to add attachment"]})

        return attrs


class FoodListSerializer(serializers.ModelSerializer):
    images = FoodAttachmentSerializer(many=True, read_only=True, source='foodattachment_set')
    restaurant = RestaurantSerializer(read_only=True)
    food_category = serializers.StringRelatedField(read_only=True)
    qty_type = serializers.StringRelatedField(read_only=True)
    meal_time_types = MealTimeTypeSerializer(read_only=True, many=True)

    class Meta:
        model = Food
        fields = (
            'id', 'name', 'price', 'description', 'images', 'food_category', 'qty', 'qty_type', 'making_time',
            'making_time_type', 'meal_time_types', 'restaurant', 'created_at', 'updated_at')


class FoodCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodCategory
        fields = ('id', 'name')

    def validate(self, attrs):
        if attrs['name']:
            if FoodCategory.objects.filter(name=attrs['name']).exists():
                raise serializers.ValidationError({"name": "This category name is already exist in the list"})

        return attrs
