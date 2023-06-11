from django.contrib.gis.db import models as geoModels
from django.contrib.gis.geos import Point
from django.db import models
from django.db.models import Max, Min
from django.utils.text import slugify

from utilities.base_models import BaseModel


# Account = get_user_model()


# Create your models here.
class Restaurant(BaseModel):
    WORKING_DAYS_OPTIONS = [
        ('sunday', 'Sunday'),
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
    ]
    Food_STATUS_OPTIONS = [
        ('pending', 'Pending'),
        ('published', 'Published')
    ]
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    slug = models.SlugField(max_length=100, unique=True, null=True)
    address = models.CharField(max_length=255)
    status = models.CharField(choices=Food_STATUS_OPTIONS, max_length=15, default='pending')
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    opening_day = models.CharField(choices=WORKING_DAYS_OPTIONS, max_length=10, blank=True)
    closing_day = models.CharField(choices=WORKING_DAYS_OPTIONS, max_length=10, blank=True)
    lng = models.FloatField(null=True, blank=True)
    lat = models.FloatField(null=True, blank=True)
    point = geoModels.PointField(null=True, blank=True)
    rating = models.FloatField(default=0, null=True, blank=True, db_index=True)
    image = models.ImageField(upload_to='restaurant', null=True, blank=True)
    is_scraped = models.BooleanField(default=False)
    scraped_url = models.URLField(null=True, blank=True)
    min_price = models.FloatField(null=True, blank=True, default=0)
    max_price = models.FloatField(null=True, blank=True, default=0)

    features = models.ManyToManyField('RestaurantFeature', blank=True)
    payment_methods = models.ManyToManyField('RestaurantPaymentMethod', blank=True)
    food_categories = models.ManyToManyField('foods.FoodCategory', blank=True)
    country = models.ForeignKey('locations.Country', on_delete=models.CASCADE, null=True)
    city = models.ForeignKey('locations.City', on_delete=models.CASCADE, null=True)
    state = models.ForeignKey('locations.StateOrDivision', on_delete=models.CASCADE, null=True)
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE, null=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.slug = self.create_unique_slug()
        if self.lng and self.lat:
            self.point = Point(float(self.lng), float(self.lat))
        super().save(*args, **kwargs)

    def create_unique_slug(self):
        suffix = 0
        slug = slugify(self.name)
        if self.slug == slug:
            return slug

        try:
            slug_arr = self.slug.split('-')
            suffix = int(slug_arr[-1])
            slug_arr.pop()
            slug_arr_jon = '-'
            suffix_less_slug = slug_arr_jon.join(slug_arr)
            if suffix_less_slug == slug:
                return self.slug
        except:
            pass

        if not Restaurant.objects.filter(slug=slug).exists():
            return slug
        else:
            while True:
                suffix += 1
                temp = f"{slug}-{suffix}"
                if not Restaurant.objects.filter(slug=temp).exists():
                    slug = temp
                    break
        return slug

    def get_min_price(self):
        return self.food_set.all().aggregate(Min('price'))['price__min']

    def get_max_price(self):
        return self.food_set.all().aggregate(Max('price'))['price__max']

    def calculate_rating(self):
        list = []
        ratings = self.restaurantrating_set.all()
        for rating in ratings:
            list.append(rating.rating)
        average_rating = sum(list) / len(list)
        self.rating = average_rating
        self.save()

    def has_favorites(self, user):
        if not user.is_anonymous:
            return self.favoriterestaurant_set.filter(user=user).exists()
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

    @staticmethod
    def choices_option_list(arr):
        option_list = []
        for status in arr:
            option_list.append({
                'value': status[0],
                'label': status[1]
            })
        return option_list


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


class RestaurantDraft(BaseModel):
    DRAFT_STATUS_OPTION = [
        ('update', 'Update'),
        ('create', 'Create')
    ]
    name = models.CharField(max_length=255)
    description = models.TextField()
    address = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField()
    opening_time = models.TimeField()
    closing_time = models.TimeField()
    lng = models.FloatField(blank=True)
    lat = models.FloatField(blank=True)
    point = geoModels.PointField(null=True, blank=True)
    is_approved = models.BooleanField(default=False)
    image = models.ImageField(upload_to='restaurant_draft', null=True, blank=True)
    draft_status = models.CharField(choices=DRAFT_STATUS_OPTION, max_length=6)

    features = models.ManyToManyField('RestaurantFeature')
    payment_methods = models.ManyToManyField('RestaurantPaymentMethod')
    food_categories = models.ManyToManyField('foods.FoodCategory')
    restaurant = models.ForeignKey('Restaurant', on_delete=models.CASCADE)
    country = models.ForeignKey('locations.Country', on_delete=models.CASCADE, null=True)
    city = models.ForeignKey('locations.City', on_delete=models.CASCADE, null=True)
    state = models.ForeignKey('locations.StateOrDivision', on_delete=models.CASCADE, null=True)
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)

    def __str__(self):
        return self.name


class DeleteRestaurantDraft(BaseModel):
    delete_reason = models.TextField(blank=True)

    restaurant = models.ForeignKey('Restaurant', on_delete=models.CASCADE)
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)
