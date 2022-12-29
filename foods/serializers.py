from django.contrib.auth import get_user_model
from rest_framework import serializers

from foods.models import Food, FoodCategory, MealTimeType

Account = get_user_model()


class FoodCategoriesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Food
        fields = ('id', 'name')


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


class FoodListSerializer(serializers.ModelSerializer):
    # restaurant = RestaurantSerializer(read_only=True)
    food_category = serializers.StringRelatedField(read_only=True)
    qty_type = serializers.StringRelatedField(read_only=True)
    meal_time_types = MealTimeTypeSerializer(read_only=True, many=True)

    class Meta:
        model = Food
        fields = (
            'id', 'name', 'description', 'price', 'food_category', 'qty', 'qty_type', 'making_time', 'meal_time_types',
            'restaurant', 'created_at', 'updated_at', 'image')


class FoodCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodCategory
        fields = ('id', 'name')

    def validate(self, attrs):
        if attrs['name']:
            if FoodCategory.objects.filter(name=attrs['name']).exists():
                raise serializers.ValidationError({"name": "This category name is already exist in the list"})

        return attrs
