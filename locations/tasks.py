from backend import celery_app
from .models import City


@celery_app.task()
def update_min_max_price():
    prices = []
    cities = City.objects.filter(total_restaurants__gt=0)

    for city in cities:
        restaurants = city.restaurant_set.filter(status='published')
        for restaurant in restaurants:
            foods = restaurant.food_set.filter(status='published')
            for food in foods:
                if food.price:
                    prices.append(food.price)
                else:
                    pass

        if not prices:
            city.min_price = 0
            city.max_price = 0
            city.save()
        else:
            city.min_price = min(prices)
            city.max_price = max(prices)
            city.save()

        prices = []
