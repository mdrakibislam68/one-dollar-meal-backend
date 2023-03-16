from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import ugettext_lazy as _

from foods.models import Food
from restaurants.models import Restaurant
from .managers import AccountManager

from PIL import Image
import io


# Create your models here.
class Account(AbstractUser):
    GENDER_CHOICES = (
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    )

    username = None
    email = models.EmailField(_('email address'), unique=True)
    avatar = models.ImageField(upload_to='avatars', null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    country = models.ForeignKey('locations.Country', on_delete=models.SET_NULL, null=True)
    city = models.ForeignKey('locations.City', on_delete=models.SET_NULL, null=True)
    state = models.ForeignKey('locations.StateOrDivision', on_delete=models.SET_NULL, null=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, null=True)
    has_restaurants = models.BooleanField(default=False)
    address = models.CharField(max_length=100, null=True)
    about = models.TextField(blank=True)
    wishlist_public_visibility = models.BooleanField(default=True)
    tasted_items_public_visibility = models.BooleanField(default=True)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = AccountManager()

    def activity_info(self):
        submitted_restaurants = self.restaurant_set.all()
        submitted_foods = []
        if submitted_restaurants:
            for restaurant in submitted_restaurants:
                submitted_foods.append(restaurant.food_set.all().count())
        submitted_foods = sum(submitted_foods)
        reviewed_foods = Food.objects.filter(foodrating__user_id= self.id).distinct().count()
        reviewed_restaurant = Restaurant.objects.filter(restaurantrating__user_id=self.id).distinct().count()
        try:
            avatar = self.avatar.url
        except:
            avatar = None

        return ({
            "name": f"{self.first_name} {self.last_name}" ,
            "avatar": avatar,
            "address": self.address,
            "submitted_restaurants": submitted_restaurants.count(),
            "submitted_foods": submitted_foods,
            "reviewed_foods": reviewed_foods,
            "reviewed_restaurant": reviewed_restaurant,
        })


    def __str__(self):
        return self.email
