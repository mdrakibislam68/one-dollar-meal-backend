from django.db import models


# Create your models here.
class Country(models.Model):
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=2)
    lng = models.FloatField(blank=True)
    lat = models.FloatField(blank=True)

    def __str__(self):
        return self.name


class City(models.Model):
    name = models.CharField(max_length=50)
    country = models.ForeignKey(Country, on_delete=models.CASCADE)
    total_restaurants = models.PositiveIntegerField(default=0)
    total_foods = models.PositiveIntegerField(default=0)
    lng = models.FloatField(blank=True)
    lat = models.FloatField(blank=True)
    image = models.ImageField(upload_to='cities', null=True, blank=True)

    def __str__(self):
        return self.name
