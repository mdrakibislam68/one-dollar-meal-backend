from django.contrib.postgres.fields import ArrayField
from django.db import models


# Create your models here.
class Country(models.Model):
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=2)
    iso3 = models.CharField(max_length=3, blank=True)
    phone_code = ArrayField(models.CharField(max_length=10, blank=True), blank=True, default=list)
    capital = models.CharField(max_length=50, blank=True)
    currency = models.CharField(max_length=50, blank=True)
    currency_symbol = models.CharField(max_length=10, blank=True)
    region = models.CharField(max_length=50, blank=True)
    subregion = models.CharField(max_length=50, blank=True)
    emoji = models.CharField(max_length=10, blank=True)
    timezone_name = models.CharField(max_length=50, blank=True)
    timezone_offset = models.CharField(max_length=50, blank=True)
    timezone_dst_offset = models.CharField(max_length=50, blank=True)
    lat = models.CharField(max_length=50, blank=True)
    lng = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.name


class StateOrDivision(models.Model):
    name = models.CharField(max_length=255)
    country = models.ForeignKey('Country', on_delete=models.CASCADE)
    country_code = models.CharField(max_length=2)
    lat = models.CharField(max_length=50, blank=True, null=True)
    lng = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.name


class City(models.Model):
    name = models.CharField(max_length=255)
    country = models.ForeignKey(Country, on_delete=models.CASCADE)
    state_or_division = models.ForeignKey(StateOrDivision, on_delete=models.CASCADE, blank=True, null=True)
    total_restaurants = models.PositiveIntegerField(default=0)
    total_foods = models.PositiveIntegerField(default=0)
    lng = models.CharField(max_length=50, blank=True, null=True)
    lat = models.CharField(max_length=50, blank=True, null=True)
    image = models.ImageField(upload_to='cities', null=True, blank=True)

    def __str__(self):
        return self.name
