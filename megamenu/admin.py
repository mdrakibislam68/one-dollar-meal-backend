from django.contrib import admin
from django.forms import ModelForm
from leaflet.admin import LeafletGeoAdmin

from .models import FoodsDropdown, RestaurantsDropdown


class FoodsDropdownForm(ModelForm):
    class Meta:
        model = FoodsDropdown
        fields = ['title', 'city']


class RestaurantsDropdownForm(ModelForm):
    class Meta:
        model = RestaurantsDropdown
        fields = ['title', 'city']


class FoodsDropdownAdmin(LeafletGeoAdmin):
    list_display = ['title', 'city']
    list_filter = ['city']
    raw_id_fields = ['city']
    form = FoodsDropdownForm
    search_fields = ['title']


class RestaurantsDropdownAdmin(LeafletGeoAdmin):
    list_display = ['title', 'city']
    list_filter = ['city']
    raw_id_fields = ['city']
    form = RestaurantsDropdownForm
    search_fields = ['title']


# Register your models here.
admin.site.register(FoodsDropdown, FoodsDropdownAdmin)
admin.site.register(RestaurantsDropdown, RestaurantsDropdownAdmin)
