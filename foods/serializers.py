from django.contrib.auth import get_user_model
from rest_framework import serializers

from foods.models import Food, FoodCategory, MealTimeType, FoodAttachment, FavoriteFood, QtyType, FoodNutrition, \
    FoodAndFoodNutrition, FoodAndMealTimeType, FoodDraft
from restaurants.models import Restaurant
from restaurants.serializers import RestaurantInFoodListSerializer, RestaurantPaymentMethodSerializer

Account = get_user_model()


class FoodSerializer(serializers.ModelSerializer):
    food_nutrition = serializers.PrimaryKeyRelatedField(many=True, queryset=FoodNutrition.objects.all())
    meal_time_types = serializers.PrimaryKeyRelatedField(many=True, queryset=MealTimeType.objects.all())
    nutrition_values = serializers.JSONField(write_only=True, required=True)

    class Meta:
        model = Food
        exclude = ['rating']

    def validate(self, attrs):
        user = None
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            user = request.user
        owner_restaurant = Restaurant.objects.filter(user=user, is_approved=True)
        if attrs['restaurant'] not in owner_restaurant:
            raise serializers.ValidationError("Invalid restaurant or the restaurant not approved yet")

        return attrs

    def create(self, validated_data):
        meal_time_types = validated_data.pop('meal_time_types')
        food_nutrition = validated_data.pop('food_nutrition')
        nutrition_values = validated_data.pop('nutrition_values')

        food = Food.objects.create(**validated_data)

        for meal_time_type in meal_time_types:
            food.meal_time_types.add(meal_time_type)

        for nutrition in food_nutrition:
            for nutrition_value in nutrition_values:
                if nutrition.id == nutrition_value['id']:
                    food.food_nutrition.add(nutrition, through_defaults={'value': nutrition_value['value'],
                                                                         'value_type': nutrition_value['value_type']})

        food.save()
        country = food.restaurant.country
        country.get_total_food()
        city = food.restaurant.city
        city.get_total_food()
        return food

    def update(self, instance, validated_data):
        meal_time_types = validated_data.pop('meal_time_types')
        food_nutrition = validated_data.pop('food_nutrition')
        nutrition_values = validated_data.pop('nutrition_values')

        instance = super().update(instance, validated_data)

        instance.meal_time_types.clear()
        instance.food_nutrition.clear()

        for meal_time_type in meal_time_types:
            instance.meal_time_types.add(meal_time_type)

        for nutrition in food_nutrition:
            for nutrition_value in nutrition_values:
                if nutrition.id == nutrition_value['id']:
                    instance.food_nutrition.add(nutrition, through_defaults={'value': nutrition_value['value'],
                                                                             'value_type': nutrition_value[
                                                                                 'value_type']})

        return instance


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
        pk = self.context.get("pk")
        total_attachment = FoodAttachment.objects.filter(food_id=pk).count()
        if request and hasattr(request, "user"):
            user = request.user
        if pk:
            food = Food.objects.filter(id=pk, restaurant__user=user).exists()
            if not food:
                raise serializers.ValidationError({"non_field_errors": ["You don't have access to add attachment"]})
        if total_attachment == 4:
            raise serializers.ValidationError({"non_field_errors": ["You can't add more than 4 attachment"]})
        return attrs


class FoodListSerializer(serializers.ModelSerializer):
    restaurant_info = RestaurantInFoodListSerializer(read_only=True, source='restaurant')
    qty_type = serializers.StringRelatedField(read_only=True)
    favorite = serializers.SerializerMethodField()

    class Meta:
        model = Food
        fields = (
            'id', 'name', 'rating', 'price', 'favorite', 'feature_image', 'making_time', 'making_time_type', 'qty',
            'qty_type', 'description', 'restaurant_info')

    def get_favorite(self, obj):
        return obj.has_favorite(self.context['request'].user)


class FoodFavoriteUpdateSerializer(serializers.ModelSerializer):
    favorite = serializers.SerializerMethodField()

    class Meta:
        model = Food
        fields = ('id', 'favorite')

    def get_favorite(self, obj):
        return obj.has_favorite(self.context['request'].user)


class FoodTastedUpdateSerializer(serializers.ModelSerializer):
    tasted = serializers.SerializerMethodField()

    class Meta:
        model = Food
        fields = ('id', 'tasted')

    def get_tasted(self, obj):
        return obj.has_tasted(self.context['request'].user)


class ShortFoodListSerializer(serializers.ModelSerializer):
    qty_type = serializers.StringRelatedField(read_only=True)
    favorite = serializers.SerializerMethodField()

    class Meta:
        model = Food
        fields = (
            'id', 'name', 'price', 'favorite', 'feature_image', 'making_time', 'making_time_type', 'qty', 'qty_type',
            'description'
        )

    def get_favorite(self, obj):
        return obj.has_favorite(self.context['request'].user)


class FoodNutritionDetailSerializer(serializers.ModelSerializer):
    name = serializers.ReadOnlyField(source='food_nutrition.name')
    nutrition_id = serializers.ReadOnlyField(source='food_nutrition.id')

    class Meta:
        model = FoodAndFoodNutrition
        fields = ('id', 'nutrition_id', 'name', 'value', 'value_type')


class QuantityTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = QtyType
        fields = ('id', 'name')


class ManyToManyMealTimeTypeSerializer(serializers.ModelSerializer):
    name = serializers.ReadOnlyField(source='mealtimetype.name')
    meal_type_id = serializers.ReadOnlyField(source='mealtimetype.id')

    class Meta:
        model = FoodAndMealTimeType
        fields = ('id', 'meal_type_id', 'name')


class FoodDetailSerializer(serializers.ModelSerializer):
    payment_methods = RestaurantPaymentMethodSerializer(read_only=True, many=True, source='restaurant.payment_methods')
    restaurant_info = RestaurantInFoodListSerializer(read_only=True, source='restaurant')
    phone = serializers.CharField(read_only=True, source='restaurant.phone')
    lng = serializers.FloatField(read_only=True, source='restaurant.lng')
    lat = serializers.FloatField(read_only=True, source='restaurant.lat')
    images = FoodAttachmentSerializer(read_only=True, many=True, source='foodattachment_set')
    qty_type = QuantityTypeSerializer(read_only=True)
    favorite = serializers.SerializerMethodField()
    tasted = serializers.SerializerMethodField()
    meal_time_types = ManyToManyMealTimeTypeSerializer(read_only=True, many=True, source='foodandmealtimetype_set')
    food_nutrition = FoodNutritionDetailSerializer(read_only=True, many=True, source='foodandfoodnutrition_set')

    class Meta:
        model = Food
        fields = (
            'id', 'name', 'rating', 'price', 'payment_methods', 'favorite', 'tasted', 'feature_image', 'images',
            'making_time', 'making_time_type', 'meal_time_types', 'qty', 'qty_type', 'description', 'food_category',
            'phone', 'restaurant_info', 'lat', 'lng', 'food_nutrition')

    def get_favorite(self, obj):
        return obj.has_favorite(self.context['request'].user)

    def get_tasted(self, obj):
        return obj.has_tasted(self.context['request'].user)


class FoodCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodCategory
        fields = ('id', 'name')

    def validate(self, attrs):
        if attrs['name']:
            if FoodCategory.objects.filter(name=attrs['name']).exists():
                raise serializers.ValidationError({"name": "This category name is already exist in the list"})

        return attrs


class FavoriteFoodSerializer(serializers.ModelSerializer):
    class Meta:
        model = FavoriteFood
        fields = ['id', 'food', 'user']


class PopularFoodListSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.ReadOnlyField(source='restaurant.name')
    city = serializers.ReadOnlyField(source='restaurant.city.name')
    country = serializers.ReadOnlyField(source='restaurant.country.name')
    favorite = serializers.SerializerMethodField()

    class Meta:
        model = Food
        fields = ('id', 'name', 'rating', 'price', 'favorite', 'feature_image', 'restaurant_name', 'city', 'country')

    def get_favorite(self, obj):
        return obj.has_favorite(self.context['request'].user)


class QtyTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = QtyType
        fields = "__all__"


class OwnerRestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ['id', 'name']


class OwnerFoodListSerializer(serializers.ModelSerializer):
    type = MealTimeTypeSerializer(read_only=True, many=True, source='meal_time_types')
    qty_type = serializers.StringRelatedField(read_only=True)
    restaurant = OwnerRestaurantSerializer(read_only=True)

    class Meta:
        model = Food
        fields = (
            'id', 'feature_image', 'name', 'type', 'restaurant', 'created_at', 'qty', 'qty_type', 'making_time',
            'making_time_type'
        )


class FoodNutritionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodNutrition
        fields = ('id', 'name')


class QuickAddFoodListSerializer(serializers.ModelSerializer):
    qty_type = serializers.StringRelatedField(read_only=True)
    restaurant_name = serializers.StringRelatedField(read_only=True, source='restaurant')

    class Meta:
        model = Food
        fields = (
            'id', 'name', 'restaurant_name', 'price', 'feature_image', 'rating', 'making_time', 'making_time_type', 'qty',
            'qty_type',
        )


class FoodDraftSerializer(serializers.ModelSerializer):
    food_nutrition = serializers.PrimaryKeyRelatedField(many=True, queryset=FoodNutrition.objects.all())
    meal_time_types = serializers.PrimaryKeyRelatedField(many=True, queryset=MealTimeType.objects.all())
    nutrition_values = serializers.JSONField(write_only=True, required=True)

    class Meta:
        model = FoodDraft
        exclude = ['draft_status', 'is_approved', 'user', 'food']

    def create(self, validated_data):
        meal_time_types = validated_data.pop('meal_time_types')
        food_nutrition = validated_data.pop('food_nutrition')
        nutrition_values = validated_data.pop('nutrition_values')

        food_draft = FoodDraft.objects.create(**validated_data)

        for meal_time_type in meal_time_types:
            food_draft.meal_time_types.add(meal_time_type)

        for nutrition in food_nutrition:
            for nutrition_value in nutrition_values:
                if nutrition.id == nutrition_value['id']:
                    food_draft.food_nutrition.add(nutrition, through_defaults={'value': nutrition_value['value'],
                                                                               'value_type': nutrition_value[
                                                                                   'value_type']})

        food_draft.save()
        return food_draft

    def update(self, instance, validated_data):
        meal_time_types = validated_data.pop('meal_time_types')
        food_nutrition = validated_data.pop('food_nutrition')
        nutrition_values = validated_data.pop('nutrition_values')

        instance = super().update(instance, validated_data)

        instance.meal_time_types.clear()
        instance.food_nutrition.clear()

        for meal_time_type in meal_time_types:
            instance.meal_time_types.add(meal_time_type)

        for nutrition in food_nutrition:
            for nutrition_value in nutrition_values:
                if nutrition.id == nutrition_value['id']:
                    instance.food_nutrition.add(nutrition, through_defaults={'value': nutrition_value['value'],
                                                                             'value_type': nutrition_value[
                                                                                 'value_type']})

        return instance


class FoodDraftListSerializer(serializers.ModelSerializer):
    type = MealTimeTypeSerializer(read_only=True, many=True, source='meal_time_types')
    qty_type = serializers.StringRelatedField(read_only=True)
    restaurant = OwnerRestaurantSerializer(read_only=True)

    class Meta:
        model = FoodDraft
        fields = (
            'id', 'feature_image', 'name', 'type', 'restaurant', 'created_at', 'qty', 'qty_type', 'making_time',
            'making_time_type'
        )
