from django.core.management.base import BaseCommand
from foods.models import FoodCategory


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
