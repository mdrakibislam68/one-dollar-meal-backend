from .models import Country, StateOrDivision, City
from rest_framework import serializers

class CountryShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ('id', 'name', 'code')


class CountrySerializer(serializers.ModelSerializer):

    class Meta:
        model = Country
        fields = '__all__'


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

    class Meta:
        model = City
        fields = '__all__'

class CityOptionSerializer(serializers.ModelSerializer):

    class Meta:
        model = City
        fields = ('id', 'name')

class RegionSerializer(serializers.Serializer):
    subregion = serializers.CharField(max_length=255)
