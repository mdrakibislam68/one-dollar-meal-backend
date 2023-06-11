import os
from html import unescape

from django.contrib.auth import get_user_model
from django.utils.html import strip_tags
from rest_framework import serializers

from foods.models import FoodCategory
from locations.models import City, Country
from restaurants.models import Restaurant, RestaurantFeature, RestaurantPaymentMethod, FavoriteRestaurant, \
    RestaurantDraft, DeleteRestaurantDraft

Account = get_user_model()

from PIL import Image
import io
from rest_framework.exceptions import ValidationError
from django.core.files.uploadedfile import InMemoryUploadedFile


# RestaurantFeature
class RestaurantFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantFeature
        fields = ('id', 'name')

    def validate(self, attrs):
        if attrs['name']:
            if RestaurantFeature.objects.filter(name=attrs['name']).exists():
                raise serializers.ValidationError({"name": "This feature name is already exist in the feature list"})

        return attrs


# RestaurantPaymentMethod
class RestaurantPaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantPaymentMethod
        fields = ('id', 'name')

    def validate(self, attrs):
        if attrs['name']:
            if RestaurantPaymentMethod.objects.filter(name=attrs['name']).exists():
                raise serializers.ValidationError(
                    {"name": "This method name is already exist in the payment method list"})

        return attrs


# FoodCategories
class FoodCategoriesSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodCategory
        fields = ('id', 'name')


# RestaurantCreate
class RestaurantCreateSerializer(serializers.ModelSerializer):
    image = serializers.ImageField()

    class Meta:
        model = Restaurant
        fields = (
            'id', 'name', 'description', 'address', 'phone', 'email', 'website', 'country', 'state', 'city',
            'opening_day', 'closing_day', 'opening_time', 'closing_time', 'lng', 'lat', 'image', 'features',
            'food_categories', 'payment_methods'
        )

    def validate_image(self, value):
        """
        Compresses the image and returns a new InMemoryUploadedFile object
        """

        if value:

            if value.size >= 4194304:
                raise ValidationError("File size too big!")
            else:
                img = Image.open(value)

                # Image watermark
                width, height = img.size

                # calculating logo size based on the main image
                logo_width = (60 / 100) * width
                logo_height = logo_width / 1.96

                logo_path = os.path.join(os.path.dirname(__file__), 'logo.png')
                img_logo = Image.open(logo_path)

                img_logo = img_logo.resize(
                    (int(logo_width), int(logo_height))
                )

                # Calculating the coordinates to center the logo
                x = int((width - logo_width) // 2)
                y = int((height - logo_height) // 2)

                img.paste(img_logo, (x, y), img_logo)

                output = io.BytesIO()

                if img.mode in ("RGBA", "P"):
                    img.save(output, format='PNG', optimize=True, compress_level=9)
                else:
                    img.save(output, format='JPEG', quality=60)
                output.seek(0)

                if img.mode in ("RGBA", "P"):
                    compressed_image_file = InMemoryUploadedFile(
                        output,
                        'ImageField',
                        value.name,
                        'image/PNG',
                        output.tell(),
                        None
                    )
                else:
                    compressed_image_file = InMemoryUploadedFile(
                        output,
                        'ImageField',
                        value.name,
                        'image/jpeg',
                        output.tell(),
                        None
                    )
                return compressed_image_file


class RestaurantCitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ('id', 'name')


class RestaurantCountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ('id', 'name')


class RestaurantStateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ('id', 'name')


# RestaurantUpdate
class RestaurantUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = (
            'name', 'description', 'address', 'phone', 'email', 'website', 'opening_day', 'closing_day', 'opening_time',
            'closing_time', 'lng', 'lat', 'city', 'country'
        )


# RestaurantSerializer
class RestaurantSerializer(serializers.ModelSerializer):
    features = RestaurantFeatureSerializer(many=True)
    payment_methods = RestaurantPaymentMethodSerializer(many=True)
    food_categories = FoodCategoriesSerializer(many=True)
    city = RestaurantCitySerializer()
    country = RestaurantCountrySerializer()
    state = RestaurantStateSerializer()
    favorite = serializers.SerializerMethodField()
    min_price = serializers.ReadOnlyField(source='get_min_price')
    max_price = serializers.ReadOnlyField(source='get_max_price')
    rating_count = serializers.ReadOnlyField(source='restaurantrating_set.count')

    class Meta:
        model = Restaurant
        fields = (
            'id', 'name', 'slug', 'min_price', 'max_price', 'description', 'address', 'state', 'phone', 'email',
            'website', 'rating', 'country', 'city', 'user', 'favorite', 'opening_day', 'closing_day', 'opening_time',
            'closing_time', 'lng', 'lat', 'image', 'features', 'food_categories', 'payment_methods', 'rating_count'
        )

    def get_favorite(self, obj):
        return obj.has_favorites(self.context['request'].user)


class OwnerRestaurantListSerializer(serializers.ModelSerializer):
    city = RestaurantCitySerializer()
    country = RestaurantCountrySerializer()

    class Meta:
        model = Restaurant
        fields = ('id', 'name', 'image', 'slug', 'status', 'address', 'country', 'city', 'phone', 'email', 'website')


class RestaurantInFoodListSerializer(serializers.ModelSerializer):
    features = RestaurantFeatureSerializer(many=True)
    city = serializers.StringRelatedField()
    country = serializers.StringRelatedField()

    class Meta:
        model = Restaurant
        fields = ('id', 'name', 'slug', 'features', 'address', 'city', 'country', 'opening_time', 'closing_time')

    def get_favorite(self, obj):
        return obj.has_favorites(self.context['request'].user)


class RestaurantShortSerializer(serializers.ModelSerializer):
    city = serializers.StringRelatedField()
    state = serializers.StringRelatedField()
    country = serializers.StringRelatedField()
    food_categories = FoodCategoriesSerializer(many=True)
    payment_methods = RestaurantPaymentMethodSerializer(many=True)
    favorite = serializers.SerializerMethodField()
    min_price = serializers.ReadOnlyField(source='get_min_price')
    max_price = serializers.ReadOnlyField(source='get_max_price')

    class Meta:
        model = Restaurant
        fields = (
            'id', 'name', 'slug', 'min_price', 'max_price', 'favorite', 'rating', 'image', 'country', 'state', 'city',
            'food_categories', 'payment_methods', 'updated_at')

    def get_favorite(self, obj):
        return obj.has_favorites(self.context['request'].user)


class RestaurantListSerializer(serializers.ModelSerializer):
    city = serializers.StringRelatedField()
    country = serializers.StringRelatedField()
    food_categories = FoodCategoriesSerializer(many=True)
    favorite = serializers.SerializerMethodField()

    class Meta:
        model = Restaurant
        fields = (
            'id', 'name', 'slug', 'favorite', 'rating', 'phone', 'image', 'description', 'address', 'city', 'country',
            'opening_time', 'closing_time', 'food_categories', 'updated_at')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        description = unescape(strip_tags(instance.description))
        data['description'] = description if len(description) <= 75 else description[:75] + '...'
        return data

    def get_favorite(self, obj):
        return obj.has_favorites(self.context['request'].user)


# FavoriteRestaurant
class FavoriteRestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = FavoriteRestaurant
        fields = ('id', 'restaurant')


class FavoriteRestaurantUpdateSerializer(serializers.ModelSerializer):
    favorite = serializers.SerializerMethodField()

    class Meta:
        model = Restaurant
        fields = ('id', 'favorite')

    def get_favorite(self, obj):
        return obj.has_favorites(self.context['request'].user)


class PopularRestaurantSerializer(serializers.ModelSerializer):
    food_categories = FoodCategoriesSerializer(many=True)
    # TODO Need to handle favorites check on front-end, this operation is expensive here
    favorite = serializers.SerializerMethodField()
    city = serializers.StringRelatedField()
    country = serializers.StringRelatedField()

    class Meta:
        model = Restaurant
        fields = ('id', 'name', 'slug', 'food_categories', 'image', 'rating', 'favorite', 'city', 'country',
                  'min_price', 'max_price')

    def get_favorite(self, obj):
        return obj.has_favorites(self.context['request'].user)


class RestaurantsImportSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate(self, attrs):
        if attrs['file'] and not attrs['file'].name.endswith('.csv'):
            raise serializers.ValidationError({"file": "File extension must be .csv"})

        return attrs


class RestaurantsDraftSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantDraft
        exclude = ['is_approved', 'draft_status', 'restaurant', 'user']

    def create(self, validated_data):
        features = validated_data.pop('features')
        payment_methods = validated_data.pop('payment_methods')
        food_categories = validated_data.pop('food_categories')

        restaurant_draft = RestaurantDraft.objects.create(**validated_data)

        for feature in features:
            restaurant_draft.features.add(feature)

        for payment_method in payment_methods:
            restaurant_draft.payment_methods.add(payment_method)

        for food_categorie in food_categories:
            restaurant_draft.food_categories.add(food_categorie)

        restaurant_draft.save()
        return restaurant_draft

    def update(self, instance, validated_data):
        features = validated_data.pop('features')
        payment_methods = validated_data.pop('payment_methods')
        food_categories = validated_data.pop('food_categories')

        instance = super().update(instance, validated_data)

        instance.features.clear()
        instance.payment_methods.clear()
        instance.food_categories.clear()

        for feature in features:
            instance.features.add(feature)

        for payment_method in payment_methods:
            instance.payment_methods.add(payment_method)

        for food_categorie in food_categories:
            instance.food_categories.add(food_categorie)

        return instance


class RestaurantsDraftListSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantDraft
        fields = (
            'id', 'name', 'address'
        )


class RestaurantQuickAddListSerializer(serializers.ModelSerializer):
    city = serializers.StringRelatedField()
    state = serializers.StringRelatedField()
    country = serializers.StringRelatedField()

    class Meta:
        model = Restaurant
        fields = (
            'id', 'name', 'slug', 'rating', 'image', 'address', 'city', 'state', 'country', 'opening_day',
            'closing_day', 'opening_time', 'closing_time')


class QuickRestaurantCreateSerializer(serializers.ModelSerializer):
    slug = serializers.ReadOnlyField()

    class Meta:
        model = Restaurant
        fields = (
            'id', 'name', 'slug', 'address', 'country', 'state', 'city', 'image'
        )


class RestaurantDeleteRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeleteRestaurantDraft
        fields = ('id', 'delete_reason')


class RestaurantDeleteRequestListSerializer(serializers.ModelSerializer):
    restaurant = OwnerRestaurantListSerializer()

    class Meta:
        model = DeleteRestaurantDraft
        fields = ('id', 'restaurant')
