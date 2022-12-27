from django.contrib import admin
from .models import RestaurantRating, FoodRating

# Register your models here.
admin.site.register(RestaurantRating)
admin.site.register(FoodRating)