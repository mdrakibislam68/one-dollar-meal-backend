from django.contrib import admin
from .models import Food, FavoriteFood, FoodCategory
# Register your models here.

admin.site.register(Food)
admin.site.register(FavoriteFood)
admin.site.register(FoodCategory)
