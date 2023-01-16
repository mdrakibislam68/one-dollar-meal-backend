from .models import Country, StateOrDivision, City
from rest_framework import serializers


class CountrySerializer(serializers.ModelSerializer):

    class Meta:
        model = Country
        fields = '__all__'


class StateOrDivisionSerializer(serializers.ModelSerializer):

    class Meta:
        model = StateOrDivision
        fields = '__all__'


class CitySerializer(serializers.ModelSerializer):
    country = CountrySerializer()

    class Meta:
        model = City
        fields = '__all__'
