from django.db import models
from django.db.models import Sum, F

from utilities.base_models import BaseModel


# Create your models here.
class RestaurantRating(BaseModel):
    staff_behavior = models.PositiveIntegerField()
    food_test = models.PositiveIntegerField()
    hospitality = models.PositiveIntegerField()
    environment = models.PositiveIntegerField()
    comment = models.TextField()
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE)
    is_approved = models.BooleanField(default=False)

    @staticmethod
    def restaurant_rating_ratio(restaurant_slug):
        restaurant = RestaurantRating.objects.filter(restaurant__slug=restaurant_slug)
        if restaurant:
            total = restaurant.count()
            rating_fields = ['staff_behavior', 'food_test', 'hospitality', 'environment']
            ratings = {}

            for field in rating_fields:
                sum_field = restaurant.aggregate(Sum(field))
                average = sum_field[f'{field}__sum'] / total
                ratio = 100 / (5 / average)
                ratings[f'{field}_ratio'] = ratio

            total1 = restaurant.aggregate(
                total=Sum(F('staff_behavior') + F('food_test') + F('hospitality') + F('environment')))
            average = total1['total'] / (total * 4)
            total_ratio = 100 / (5 / average)
            ratings['total_ratio'] = total_ratio
            return ratings
        else:
            return {
                'staff_behavior': 0,
                'food_test': 0,
                'hospitality': 0,
                'environment': 0,
            }

    @property
    def rating(self):
        total_rating = self.staff_behavior + self.food_test + self.hospitality + self.environment
        return total_rating / 4

    def __str__(self):
        return self.comment


class FoodRating(BaseModel):
    food_taste = models.PositiveIntegerField(null=True)
    item_quantity = models.PositiveIntegerField(null=True)
    packaging = models.PositiveIntegerField(null=True)
    value_for_money = models.PositiveIntegerField(null=True)
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)

    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)
    food = models.ForeignKey('foods.Food', on_delete=models.CASCADE)

    @staticmethod
    def food_rating_ratio(food_slug):
        food = FoodRating.objects.filter(food__slug=food_slug)
        if food:
            total = food.count()
            rating_fields = ['food_taste', 'item_quantity', 'packaging', 'value_for_money']
            ratings = {}

            for field in rating_fields:
                sum_field = food.aggregate(Sum(field))
                average = sum_field[f'{field}__sum'] / total
                ratio = 100 / (5 / average)
                ratings[f'{field}_ratio'] = ratio

            total1 = food.aggregate(
                total=Sum(F('food_taste') + F('item_quantity') + F('packaging') + F('value_for_money')))
            average = total1['total'] / (total * 4)
            total_ratio = 100 / (5 / average)
            ratings['total_ratio'] = total_ratio
            return ratings
        else:
            return {
                'food_taste': 0,
                'item_quantity': 0,
                'packaging': 0,
                'value_for_money': 0
            }

    @property
    def ratings(self):
        try:
            if self.food_taste or self.item_quantity or self.packaging or self.value_for_money is not None:
                total_rating = int(self.food_taste) + int(self.item_quantity) + int(self.packaging) + int(
                    self.value_for_money)
                return total_rating / 4
        except:
            return 0

    def __str__(self):
        return self.comment


class RestaurantReviewReply(BaseModel):
    restaurant_rating = models.ForeignKey(RestaurantRating, on_delete=models.CASCADE)
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)
    reply = models.TextField()


class FoodReviewReply(BaseModel):
    food_rating = models.ForeignKey(FoodRating, on_delete=models.CASCADE)
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)
    reply = models.TextField()
