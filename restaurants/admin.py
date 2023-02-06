from django.contrib import admin
from .models import Restaurant, RestaurantFeature, RestaurantPaymentMethod, FavoriteRestaurant
from leaflet.admin import LeafletGeoAdmin


# Register your models here.
class RestaurantAdmin(LeafletGeoAdmin):
    list_display = ['name', 'user', 'country', 'city', 'point', 'is_approved']
    raw_id_fields = ('city', 'state', 'country', 'user')


admin.site.register(Restaurant, RestaurantAdmin)


@admin.register(RestaurantFeature)
class RestaurantFeatureAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_approved']


@admin.register(RestaurantPaymentMethod)
class RestaurantPaymentMethodAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_approved']


admin.site.register(FavoriteRestaurant)
