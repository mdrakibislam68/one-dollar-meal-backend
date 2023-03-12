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
        reviewed_foods = Food.objects.filter(restaurant__user_id= self.id).distinct().count()
        reviewed_restaurant = Restaurant.objects.filter(restaurantrating__user_id=self.id).distinct().count()
        return ({
            "name": f"{self.first_name} {self.last_name}" ,
            "avatar": self.avatar.url,
            "address": self.address,
            "submitted_restaurants": submitted_restaurants.count(),
            "submitted_foods": submitted_foods,
            "reviewed_foods": reviewed_foods,
            "reviewed_restaurant": reviewed_restaurant,
        })

    def save(self, *args, **kwargs):
        if self.avatar:
            super().save(*args, **kwargs)
            # Open the uploaded image using Pillow
            img = Image.open(self.avatar.path)
            # Create an in-memory stream
            output = io.BytesIO()
            if img.mode in ("RGBA", "P"):
                # img = img.convert("RGB")
                # img = img.resize((int(img.width * 0.5), int(img.height * 0.5)))
                img.save(output, format='PNG', optimize=True, compress_level=9)
                # Seek to the beginning of the stream
                output.seek(0)
                # Save the compressed image to the same file
                with open(self.avatar.path, 'wb') as f:
                    f.write(output.read())
                # Call the parent save method again to update the object
                super().save(*args, **kwargs)
            else:
                # Set the quality to 60%
                img.save(output, format='JPEG', quality=60)
                # Seek to the beginning of the stream
                output.seek(0)
                # Save the compressed image to the same file
                with open(self.avatar.path, 'wb') as f:
                    f.write(output.read())
                # Call the parent save method again to update the object
                super().save(*args, **kwargs)

    def __str__(self):
        return self.email
