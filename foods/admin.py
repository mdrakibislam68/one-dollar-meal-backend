from django.contrib import admin
from django.forms import ModelForm
from .models import Food, FavoriteFood, FoodCategory, QtyType, MealTimeType, FoodNutrition, FoodAttachment


# Register your models here.
class FoodAttachmentInline(admin.TabularInline):
    model = FoodAttachment
    extra = 1


class FoodForm(ModelForm):
    class Meta:
        model = Food
        exclude = ('slug',)


@admin.action(description='Mark selected food as published')
def make_published(Food, request, queryset):
    queryset.update(status='published')
    for food in queryset:
        try:
            food.restaurant.city.get_total_food()
            food.restaurant.country.get_total_food()
        except:
            pass


class FoodAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'restaurant', 'rating', 'status']
    list_filter = ['status']
    raw_id_fields = ('restaurant',)
    inlines = [FoodAttachmentInline]
    form = FoodForm
    actions = [make_published]
    search_fields = ('name',)


admin.site.register(Food, FoodAdmin)
admin.site.register(FavoriteFood)
admin.site.register(FoodCategory)
admin.site.register(QtyType)
admin.site.register(MealTimeType)
admin.site.register(FoodNutrition)
