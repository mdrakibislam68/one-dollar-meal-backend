from rest_framework import serializers
from django.contrib.auth import get_user_model

from restaurants.models import Restaurant, RestaurantFeature, RestaurantPaymentMethod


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
        exclude = ('is_approved',)

    def validate(self, attrs):
        account = get_user_model()
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            user = request.user
            print(user)
        restaurant_owner = account.objects.get(email=user)
        if not restaurant_owner.has_restaurants:
            raise serializers.ValidationError('Invalid account')
        return attrs


class RestaurantSerializer(serializers.ModelSerializer):
    features = RestaurantFeatureSerializer(many=True)
    payment_methods = RestaurantPaymentMethodSerializer(many=True)

    class Meta:
        model = Restaurant
        fields = '__all__'
