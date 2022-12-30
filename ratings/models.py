from django.db import models
from utilities.base_models import BaseModel


# Create your models here.
class RestaurantRating(BaseModel):
    staff_behavior = models.PositiveIntegerField()
    food_test = models.PositiveIntegerField()
    hospitality = models.PositiveIntegerField()
    packaging = models.PositiveIntegerField()
    comment = models.TextField()

    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE)

    @property
    def rating(self):
        total_rating = self.staff_behavior + self.food_test + self.hospitality + self.packaging
        print(total_rating)
        return total_rating/4



    def __str__(self):
        return self.comment


class FoodRating(BaseModel):
    ratings = models.PositiveIntegerField(null=True)
    comment = models.TextField()

    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)
    food = models.ForeignKey('foods.Food', on_delete=models.CASCADE)

    def __str__(self):
        return self.comment
