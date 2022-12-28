from django.contrib import admin
from .models import Restaurant, RestaurantFeature, RestaurantPaymentMethod, FavoriteRestaurant


# Register your models here.
@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'country',  'city', 'is_approved']


admin.site.register(RestaurantFeature)
admin.site.register(RestaurantPaymentMethod)
admin.site.register(FavoriteRestaurant)
