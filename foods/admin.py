from django.contrib import admin
from .models import Food, FavoriteFood, FoodCategory, QtyType, MealTimeType, FoodNutrition


# Register your models here.
class FoodAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'restaurant', 'rating']
    raw_id_fields = ('restaurant',)


admin.site.register(Food, FoodAdmin)

admin.site.register(FavoriteFood)
admin.site.register(FoodCategory)
admin.site.register(QtyType)
admin.site.register(MealTimeType)
admin.site.register(FoodNutrition)
