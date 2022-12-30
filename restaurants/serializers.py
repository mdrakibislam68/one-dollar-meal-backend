from django.contrib.auth import get_user_model
from rest_framework import serializers

from foods.models import FoodCategory
from restaurants.models import Restaurant, RestaurantFeature, RestaurantPaymentMethod

Account = get_user_model()


class RestaurantFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantFeature
        fields = '__all__'


class RestaurantPaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantPaymentMethod
        fields = '__all__'


class FoodCategoriesSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodCategory
        fields = ('id', 'name')


class RestaurantCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Restaurant
        fields = (
            'name', 'description', 'address', 'phone', 'email', 'website', 'country', 'city', 'opening_time',
            'closing_time', 'lng', 'lat', 'image', 'features', 'food_categories', 'payment_methods'
        )

    def validate(self, attrs):
        user = None
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            user = request.user
        restaurant_owner = Account.objects.get(email=user)
        if not restaurant_owner.has_restaurants:
            raise serializers.ValidationError('You have no access to create restaurant.')

        return attrs


class RestaurantUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Restaurant
        fields = (
            'name', 'description', 'address', 'phone', 'email', 'website', 'opening_time',
            'closing_time', 'lng', 'lat',
        )


class RestaurantSerializer(serializers.ModelSerializer):
    features = RestaurantFeatureSerializer(many=True)
    payment_methods = RestaurantPaymentMethodSerializer(many=True)
    food_categories = FoodCategoriesSerializer(many=True)
    city = serializers.StringRelatedField()
    country = serializers.StringRelatedField()

    class Meta:
        model = Restaurant
        fields = (
            'id', 'name', 'description', 'address', 'phone', 'email', 'website', 'country', 'city', 'user', 'opening_time',
            'closing_time', 'lng', 'lat', 'image', 'features', 'food_categories', 'payment_methods'
        )


class RestaurantInFoodListSerializer(serializers.ModelSerializer):
    features = RestaurantFeatureSerializer(many=True)
    city = serializers.StringRelatedField()
    country = serializers.StringRelatedField()

    class Meta:
        model = Restaurant
        fields = ('id', 'name', 'features', 'address', 'city', 'country', 'opening_time', 'closing_time')

