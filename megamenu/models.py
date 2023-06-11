from django.db import models


# Create your models here.
class RestaurantsDropdown(models.Model):
    title = models.CharField(max_length=255)
    city = models.OneToOneField('locations.City', on_delete=models.CASCADE)


class FoodsDropdown(models.Model):
    title = models.CharField(max_length=255)
    city = models.OneToOneField('locations.City', on_delete=models.CASCADE)
