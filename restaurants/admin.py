from django.contrib import admin
from .models import Restaurant, RestaurantFeature, RestaurantPaymentMethod, FavoriteRestaurant
from leaflet.admin import LeafletGeoAdmin
from django.forms import ModelForm


class RestaurantForm(ModelForm):
    class Meta:
        model = Restaurant
        exclude = ('slug',)


@admin.action(description='Mark selected restaurant as published')
def make_published(Restaurant, request, queryset):
    queryset.update(is_approved=True)

    for restaurant in queryset:
        try:
            restaurant.city.get_total_restaurant()
            restaurant.country.get_total_restaurant()
        except:
            pass


# Register your models here.
class RestaurantAdmin(LeafletGeoAdmin):
    list_display = ['name', 'user', 'country', 'city', 'point', 'is_approved']
    list_filter = ['is_approved']
    raw_id_fields = ('city', 'state', 'country', 'user')
    form = RestaurantForm
    actions = [make_published]
    search_fields = ('name',)


admin.site.register(Restaurant, RestaurantAdmin)


@admin.register(RestaurantFeature)
class RestaurantFeatureAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_approved']


@admin.register(RestaurantPaymentMethod)
class RestaurantPaymentMethodAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_approved']


admin.site.register(FavoriteRestaurant)
