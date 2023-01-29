from django.contrib import admin
from .models import Food, FavoriteFood, FoodCategory, QtyType, MealTimeType, FoodNutrition

# Register your models here.

admin.site.register(Food)
admin.site.register(FavoriteFood)
admin.site.register(FoodCategory)
admin.site.register(QtyType)
admin.site.register(MealTimeType)
admin.site.register(FoodNutrition)
