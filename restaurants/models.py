from django.db import models
from django.contrib.auth import get_user_model
from utilities.base_models import BaseModel

Account = get_user_model()


# Create your models here.
class Restaurant(BaseModel):
    name = models.CharField(max_length=50)
    description = models.TextField()
    address = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField()
    opening_time = models.TimeField()
    closing_time = models.TimeField()
    lng = models.FloatField(blank=True)
    lat = models.FloatField(blank=True)
    is_approved = models.BooleanField(default=False)
    rating = models.FloatField(default=0, null=True, blank=True)
    image = models.ImageField(upload_to='restaurant', null=True, blank=True)

    features = models.ManyToManyField('RestaurantFeature')
    payment_methods = models.ManyToManyField('RestaurantPaymentMethod')
    food_categories = models.ManyToManyField('foods.FoodCategory')
    country = models.ForeignKey('locations.Country', on_delete=models.CASCADE)
    city = models.ForeignKey('locations.City', on_delete=models.CASCADE)
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)


    def __str__(self):
        return self.name

    def calculate_rating(self):
        list = []
        ratings = self.restaurantrating_set.all()
        for rating in ratings:
           list.append(rating.rating)
        average_rating = sum(list)/len(list)
        self.rating = average_rating
        self.save()

    def get_user_profile(self, user):
        return self.user == user

    def has_favorites(self, user):
        if self.user == user:
            return self.favoriterestaurant_set.filter(user=user).exists()
        else:
            return False

    def add_or_remove_favorites(self, user):
        if self.has_favorites(user):
            self.favoriterestaurant_set.filter(user=user).delete()
        else:
            FavoriteRestaurant.objects.create(restaurant=self, user=user)

    def get_restaurant_rating(self):
        try:
            return self.restaurantrating_set.get(restaurant_id=self.id).rating
        except Exception:
            return 0


class RestaurantFeature(models.Model):
    name = models.CharField(max_length=50)

    is_approved = models.BooleanField(default=False)
    extra_feature = models.ForeignKey('Restaurant', on_delete=models.SET_NULL, null=True, blank=True)


    def __str__(self):
        return self.name


class RestaurantPaymentMethod(models.Model):
    name = models.CharField(max_length=50)

    is_approved = models.BooleanField(default=False)
    extra_payment_method = models.ForeignKey('Restaurant', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.name


class FavoriteRestaurant(BaseModel):
    restaurant = models.ForeignKey('Restaurant', on_delete=models.CASCADE)
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)

    def __str__(self):
        return self.restaurant.name
