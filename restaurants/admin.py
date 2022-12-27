from django.contrib import admin
from .models import Restaurant, RestaurantFeature, RestaurantPaymentMethod, FavoriteRestaurant

# Register your models here.
admin.site.register(Restaurant)
admin.site.register(RestaurantFeature)
admin.site.register(RestaurantPaymentMethod)
admin.site.register(FavoriteRestaurant)
