from django.core.management.base import BaseCommand
from foods.models import FoodCategory, FoodNutrition, MealTimeType
from restaurants.models import RestaurantFeature, RestaurantPaymentMethod


class Command(BaseCommand):
    def handle(self, *args, **options):
        categories = ['Afghan', 'American', 'Arabic', 'Asian', 'Bangladeshi', 'Barbecue', 'British', 'Cafe',
                      'Central Asian', 'Central European', 'Chilean', 'Chinese', 'Contemporary', 'Diner', 'European',
                      'Fast Food', 'Fruit parlours', 'Fusion', 'Greek', 'Grill', 'Healthy', 'Indian', 'International',
                      'Italian', 'Japanese', 'Japanese sweets parlour', 'Malaysian', 'Mediterranean', 'Mexican',
                      'Middle Eastern', 'Pakistani', 'Pizza', 'Seafood', 'Singaporean', 'Soups', 'South American',
                      'Southwestern', 'Spanish', 'Steakhouse', 'Thai']

        for category in categories:
            FoodCategory.objects.get_or_create(name=category, is_approved=True)
            self.stdout.write(self.style.SUCCESS(f"✔ {category}"))

        food_nutritious = ['Vitamin A', 'Thiamin', 'Riboflavin', 'Niacin', 'Pantothenic acid', 'Vitamin B6',
                           'VitaminB12',
                           'Folate', 'Vitamin C', 'Vitamin D', 'VitaminE', 'Vitamin K1', 'Betaine', 'Choline',
                           'Calcium',
                           'Copper', 'Fluoride', 'Iron', 'Magnesium', 'Manganese', 'Phosphorus', 'Potassium',
                           'Selenium',
                           'Sodium', 'Zinc', 'Protein', 'Carbohydrate', 'Fiber', 'Sugars', 'Fat',
                           'Saturated fatty acids',
                           'Monounsaturated fatty acids', 'Polyunsaturated fatty acids', 'Water', 'Ash']

        for nutrition in food_nutritious:
            FoodNutrition.objects.get_or_create(name=nutrition, is_approved=True)
            self.stdout.write(self.style.SUCCESS(f"✔ {nutrition}"))

        meals = ['Breakfast', 'Lunch', 'Dinner', 'Snack', 'Buffet']

        for meal in meals:
            MealTimeType.objects.get_or_create(name=meal)
            self.stdout.write(self.style.SUCCESS(f"✔ {meal}"))

        restaurant_features = ['Delivery', 'Takeout', 'Reservations', 'Seating', 'Wheelchair Accessible',
                               'Serves Alcohol', 'Free Wifi', 'Accepts Credit Cards', 'Table Service', 'Buffet',
                               'Street Parking',
                               'Digital Payments', 'Wine and Beer', 'Family style', 'Outdoor Seating', 'Full Bar',
                               'Television',
                               'Dog Friendly', 'Non-smoking restaurants', ]
        for feature in restaurant_features:
            RestaurantFeature.objects.get_or_create(name=feature, is_approved=True)
            self.stdout.write(self.style.SUCCESS(f"✔ {feature}"))

        payment_methods = ['Cash', 'Credit Card', 'Debit Card', 'PayPal', 'Apple Pay', 'Google Pay', 'Samsung Pay']

        for method in payment_methods:
            RestaurantPaymentMethod.objects.get_or_create(name=method, is_approved=True)
            self.stdout.write(self.style.SUCCESS(f"✔ {method}"))
