from rest_framework import serializers

from .models import Country, StateOrDivision, City


class CountryShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ('id', 'name', 'code')


class StateOrDivisionShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = StateOrDivision
        fields = ('id', 'name',)


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ('id', 'name',)


class CountryOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ('id', 'name')


class StateOrDivisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StateOrDivision
        fields = '__all__'


class StateOrDivisionOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StateOrDivision
        fields = ('id', 'name')


class CitySerializer(serializers.ModelSerializer):
    country = CountryShortSerializer()
    pricing = serializers.ReadOnlyField(source='get_min_and_max__price')
    state_or_division = StateOrDivisionShortSerializer()

    class Meta:
        model = City
        fields = ('id', 'name', 'state_or_division', 'popular', 'rising', 'rating', 'country', 'pricing', 'total_foods',
                  'total_restaurants', 'image')


class CityWithRestaurantSerializer(serializers.ModelSerializer):
    state_or_division = StateOrDivisionShortSerializer()

    class Meta:
        model = City
        fields = ('id', 'name', 'state_or_division', 'updated_at')


class CityOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ('id', 'name')


class RegionSerializer(serializers.Serializer):
    subregion = serializers.CharField(max_length=255)
