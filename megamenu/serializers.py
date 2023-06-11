from rest_framework import serializers

from locations.models import City
from locations.serializers import CountryShortSerializer, StateOrDivisionShortSerializer
from .models import FoodsDropdown, RestaurantsDropdown


class CityShortSerializer(serializers.ModelSerializer):
    country = CountryShortSerializer()
    state_or_division = StateOrDivisionShortSerializer()

    class Meta:
        model = City
        fields = ('id', 'name', 'state_or_division', 'country')


class FoodDropDownSerializer(serializers.ModelSerializer):
    city = CityShortSerializer(read_only=True)

    class Meta:
        model = FoodsDropdown
        fields = ('id', 'title', 'city')


class RestaurantDropDownSerializer(serializers.ModelSerializer):
    city = CityShortSerializer(read_only=True)

    class Meta:
        model = RestaurantsDropdown
        fields = ('id', 'title', 'city')
