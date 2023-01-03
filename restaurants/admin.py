from django.contrib import admin
from .models import Restaurant, RestaurantFeature, RestaurantPaymentMethod, FavoriteRestaurant


# Register your models here.
@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'country',  'city', 'is_approved']


@admin.register(RestaurantFeature)
class RestaurantFeatureAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_approved']


@admin.register(RestaurantPaymentMethod)
class RestaurantPaymentMethodAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_approved']


admin.site.register(FavoriteRestaurant)
