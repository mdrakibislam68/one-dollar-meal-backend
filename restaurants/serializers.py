from django.contrib.auth import get_user_model
from rest_framework import serializers

from foods.serializers import FoodCategoriesSerializer
# from locations.models import City, Country
from restaurants.models import Restaurant, RestaurantFeature, RestaurantPaymentMethod

Account = get_user_model()


# class CitySerializer(serializers.ModelSerializer):
#     class Meta:
#         model = City
#         fields = ('id', 'name')
#
#
# class CountrySerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Country
#         fields = ('id', 'name')


class RestaurantFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantFeature
        fields = '__all__'


class RestaurantPaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantPaymentMethod
        fields = '__all__'


class RestaurantCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = (
            'name', 'description', 'address', 'phone', 'email', 'website', 'country', 'city', 'user', 'opening_time',
            'closing_time', 'lng', 'lat', 'features', 'food_categories', 'payment_methods'
        )

    def validate(self, attrs):
        user = None
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            user = request.user
        restaurant_owner = Account.objects.get(email=user)
        if not restaurant_owner.has_restaurants:
            raise serializers.ValidationError('Invalid account')

        return attrs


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
            'closing_time', 'lng', 'lat', 'features', 'food_categories', 'payment_methods'
        )
