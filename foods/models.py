from django.db import models

# Create your models here.
from utilities.base_models import BaseModel


class Food(BaseModel):
    TIME_TYPE_OPTIONS = [
        ('min', 'min'),
        ('hrs', 'hrs')
    ]
    name = models.CharField(max_length=50)
    price = models.FloatField()
    rating = models.FloatField(default=0, null=True, blank=True)
    description = models.TextField()
    making_time = models.PositiveIntegerField()
    making_time_type = models.CharField(choices=TIME_TYPE_OPTIONS, max_length=50, blank=True)
    qty = models.PositiveIntegerField()
    feature_image = models.ImageField(upload_to='foods', null=True)

    qty_type = models.ForeignKey('QtyType', on_delete=models.CASCADE)
    food_category = models.ForeignKey('FoodCategory', on_delete=models.CASCADE)
    meal_time_types = models.ManyToManyField('MealTimeType', through='FoodAndMealTimeType')
    food_nutrition = models.ManyToManyField('FoodNutrition', through='FoodAndFoodNutrition')
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, null=True)

    def __str__(self):
        return self.name

    def calculate_rating(self):
        list = []
        ratings = self.foodrating_set.all()
        for rating in ratings:
            list.append(rating.ratings)
        list = [i for i in list if i is not None]
        print(list)
        average_rating = int(sum(list)) / int(len(list))
        self.rating = average_rating
        self.save()

    def has_favorite(self, user):
        if not user.is_anonymous:
            return self.favoritefood_set.filter(user=user).exists()
        return False

    def add_or_remove_favorite(self, user):
        if self.has_favorite(user):
            self.favoritefood_set.filter(user=user).delete()
        else:
            FavoriteFood.objects.create(food=self, user=user)

    @staticmethod
    def choices_option_list(arr):
        option_list = []
        for status in arr:
            option_list.append({
                'key': status[0],
                'name': status[1]
            })
        return option_list


class FoodAttachment(BaseModel):
    image = models.ImageField(upload_to='foods')
    food = models.ForeignKey('Food', on_delete=models.CASCADE, null=True)

    def __str__(self):
        return self.food.name


class FoodNutrition(BaseModel):
    name = models.CharField(max_length=50)
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class FoodAndFoodNutrition(BaseModel):
    value_type_options = (
        ('microgram', 'Microgram'),
        ('milligram', 'Milligram'),
        ('gram', 'Gram'),
        ('kilogram', 'Kilogram'),
        ('ounce', 'Ounce'),
        ('pound', 'Pound'),
        ('milliliter', 'Milliliter'),
        ('liter', 'Liter'),
    )

    food = models.ForeignKey('Food', on_delete=models.CASCADE)
    food_nutrition = models.ForeignKey('FoodNutrition', on_delete=models.CASCADE)
    value = models.FloatField(default=0)
    value_type = models.CharField(max_length=50, blank=True, choices=value_type_options)

    class Meta:
        unique_together = ('food', 'food_nutrition')

    def __str__(self):
        return self.food.name

    @staticmethod
    def choices_option_list(arr):
        option_list = []
        for status in arr:
            option_list.append({
                'value': status[0],
                'label': status[1]
            })
        return option_list


class FoodCategory(models.Model):
    name = models.CharField(max_length=50)
    is_approved = models.BooleanField(default=False)
    category_for_restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.SET_NULL, null=True,
                                                blank=True)
    category_for_food = models.ForeignKey('Food', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.name


class MealTimeType(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class FoodAndMealTimeType(models.Model):
    food = models.ForeignKey('Food', on_delete=models.CASCADE)
    mealtimetype = models.ForeignKey('MealTimeType', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('food', 'mealtimetype')

    def __str__(self):
        return self.food.name


class QtyType(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class FavoriteFood(BaseModel):
    food = models.ForeignKey('Food', on_delete=models.CASCADE)
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)

    def __str__(self):
        return self.food.name
