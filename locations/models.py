import django.http
from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.contrib.gis.db import models as geoModels
from django.contrib.gis.geos import Point
from django.http import JsonResponse


# Create your models here.
class Country(models.Model):
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=2)
    iso3 = models.CharField(max_length=3, blank=True)
    phone_code = ArrayField(models.CharField(max_length=10, blank=True), blank=True, default=list)
    capital = models.CharField(max_length=50, blank=True)
    currency = models.CharField(max_length=50, blank=True)
    currency_symbol = models.CharField(max_length=10, blank=True)
    region = models.CharField(max_length=50, blank=True)
    subregion = models.CharField(max_length=50, blank=True)
    emoji = models.CharField(max_length=10, blank=True)
    timezone_name = models.CharField(max_length=50, blank=True)
    timezone_offset = models.CharField(max_length=50, blank=True)
    timezone_dst_offset = models.CharField(max_length=50, blank=True)
    lat = models.CharField(max_length=50, blank=True)
    lng = models.CharField(max_length=50, blank=True)
    point = geoModels.PointField(blank=True, null=True)

    rating = models.FloatField(null=True)
    total_restaurant = models.PositiveIntegerField(null=True, default=0)
    total_food = models.PositiveIntegerField(default=0)

    def country_rating(self):
        all_ratings = []
        cities = self.city_set.all()
        for city in cities:
            if city.rating:
                all_ratings.append(city.rating)
        try:
            country_rating = sum(all_ratings) / len(all_ratings)
            self.rating = country_rating
            self.save()
            return self
        except Exception as e:
            print('No rating found')

    def get_total_restaurant(self):
        restaurants = self.restaurant_set.filter(status='published').count()
        self.total_restaurant = restaurants
        self.save()

    def get_total_food(self):
        foods = []
        restaurants = self.restaurant_set.filter(status='published')
        for restaurant in restaurants:
            food_per_restaurant = restaurant.food_set.filter(status='published').count()
            foods.append(food_per_restaurant)
        total = sum(foods)
        self.total_food = total
        self.save()

    def save(self, *args, **kwargs):
        if self.lng and self.lat:
            self.point = Point(float(self.lng), float(self.lat))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class StateOrDivision(models.Model):
    name = models.CharField(max_length=255)
    country = models.ForeignKey('Country', on_delete=models.CASCADE)
    country_code = models.CharField(max_length=2)
    lat = models.CharField(max_length=50, blank=True, null=True)
    lng = models.CharField(max_length=50, blank=True, null=True)
    point = geoModels.PointField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if self.lng and self.lat:
            self.point = Point(float(self.lng), float(self.lat))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class City(models.Model):
    name = models.CharField(max_length=255)
    country = models.ForeignKey(Country, on_delete=models.CASCADE)
    state_or_division = models.ForeignKey(StateOrDivision, on_delete=models.CASCADE, blank=True, null=True)
    total_restaurants = models.PositiveIntegerField(default=0)
    total_foods = models.PositiveIntegerField(default=0, db_index=True)
    lng = models.CharField(max_length=50, blank=True, null=True)
    lat = models.CharField(max_length=50, blank=True, null=True)
    point = geoModels.PointField(blank=True, null=True)
    image = models.ImageField(upload_to='cities', null=True, blank=True)
    rating = models.FloatField(null=True)
    popular = models.BooleanField(default=False)
    rising = models.BooleanField(default=False)
    total_rating = models.PositiveIntegerField(null=True, default=0)  # number of rating. That means how many ratings this city has
    min_price = models.FloatField(null=True, blank=True, default=0)
    max_price = models.FloatField(null=True, blank=True, default=0)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    # def calculate_rating(self):
    #     all_ratings = []
    #     restaurants = self.restaurant_set.all()
    #     for restaurant in restaurants:
    #         ratings = restaurant.restaurantrating_set.all()
    #         for rating in ratings:
    #             all_ratings.append(rating.rating)
    #     try:
    #         number_of_rating = len(all_ratings)
    #         city_rating = sum(all_ratings) / number_of_rating
    #         self.rating = city_rating
    #         self.total_rating = number_of_rating
    #         self.save()
    #         return self
    #     except Exception as e:
    #         print('null value')

    def calculate_rating(self):
        all_ratings = []
        restaurants = self.restaurant_set.filter(status='published')
        for restaurant in restaurants:
            foods = restaurant.food_set.filter(status='published')
            for food in foods:
                if food.rating:
                    all_ratings.append(food.rating)
        try:
            number_of_rating = len(all_ratings)
            city_rating = sum(all_ratings) / number_of_rating
            self.rating = city_rating
            self.total_rating = number_of_rating
            self.save()
            return self
        except Exception as e:
            print('null value')

    def get_total_restaurant(self):
        restaurants = self.restaurant_set.filter(status='published').count()
        self.total_restaurants = restaurants
        self.save()

    def on_update(self, city):
        if self != city:
            restaurants = int(self.total_restaurants) - 1
            self.total_restaurants = restaurants
            self.save()

    def get_total_food(self):
        foods = []
        restaurants = self.restaurant_set.filter(status='published')
        for restaurant in restaurants:
            food_per_restaurant = restaurant.food_set.filter(status='published').count()
            foods.append(food_per_restaurant)
        total = sum(foods)
        self.total_foods = total
        self.save()

    # def get_min_price(self):
    #     return self.restaurant_set.all().aggregate(Min('food__price'))['price__min']

    def get_min_and_max__price(self):
        prices = []
        restaurants = self.restaurant_set.all()
        for restaurant in restaurants:
            if restaurant.food_set.all() is not None:
                for food in restaurant.food_set.all():
                    if food.price is not None and food.status == 'published':
                        prices.append(food.price)
            else:
                return {"min_price": 0,
                        "max_price": 0
                        }
        if not prices:
            return {"min_price": 0,
                    "max_price": 0
                    }
        return {"min_price": min(prices),
                "max_price": max(prices)
                }
        # return self.restaurant_set.all().aggregate(Min('food__price'))['price__min']

    def save(self, *args, **kwargs):
        if self.lng and self.lat:
            self.point = Point(float(self.lng), float(self.lat))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
