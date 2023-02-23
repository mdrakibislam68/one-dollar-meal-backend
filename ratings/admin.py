from django.contrib import admin
from .models import RestaurantRating, FoodRating, RestaurantReviewReply, FoodReviewReply

# Register your models here.
admin.site.register(RestaurantRating)
admin.site.register(FoodRating)
admin.site.register(RestaurantReviewReply)
admin.site.register(FoodReviewReply)
