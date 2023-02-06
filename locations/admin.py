from django.contrib import admin
from .models import Country, City, StateOrDivision
from leaflet.admin import LeafletGeoAdmin
# Register your models here.


class CityAdmin(LeafletGeoAdmin):
    list_display = ('name', 'country', 'state_or_division', 'rating', 'total_restaurants', 'total_foods')
    search_fields = ('name',)
    ordering = ('name',)


class StateOrDivisionAdmin(LeafletGeoAdmin):
    list_display = ('name', 'country')
    search_fields = ('name',)
    ordering = ('name',)


class CountryAdmin(LeafletGeoAdmin):
    list_display = ('name', 'code', 'total_restaurant', 'total_food')
    search_fields = ('name',)
    ordering = ('name',)


admin.site.register(Country, CountryAdmin)
admin.site.register(StateOrDivision, StateOrDivisionAdmin)
admin.site.register(City, CityAdmin)

