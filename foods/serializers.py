from django.contrib.auth import get_user_model
from rest_framework import serializers

from foods.models import Food


class CreateFoodSerializer(serializers.ModelSerializer):
    class Meta:
        model = Food
        fields = '__all__'

    def validate(self, attrs):
        account = get_user_model()
        user = None
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            user = request.user
        restaurant_owner = account.objects.get(email=user)
        if not restaurant_owner.has_restaurants:
            raise serializers.ValidationError("You have no restaurant for creating new food item")

        return attrs
