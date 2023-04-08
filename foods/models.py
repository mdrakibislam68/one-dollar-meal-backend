from django.db import models
from django.utils.text import slugify
from PIL import Image
import io
import os

# Create your models here.
from utilities.base_models import BaseModel


class Food(BaseModel):
    TIME_TYPE_OPTIONS = [
        ('min', 'min'),
        ('hrs', 'hrs')
    ]
    Food_STATUS_OPTIONS = [
        ('pending', 'Pending'),
        ('published', 'Published')
    ]

    name = models.CharField(max_length=50)
    slug = models.SlugField(max_length=100, unique=True, null=True)
    status = models.CharField(choices=Food_STATUS_OPTIONS, max_length=15, default='pending')
    price = models.FloatField(null=True, blank=True, db_index=True)
    rating = models.FloatField(default=0, null=True, blank=True, db_index=True)
    description = models.TextField(null=True, blank=True)
    making_time = models.PositiveIntegerField(null=True, blank=True)
    making_time_type = models.CharField(choices=TIME_TYPE_OPTIONS, max_length=50, blank=True)
    qty = models.PositiveIntegerField(null=True, blank=True)
    feature_image = models.ImageField(upload_to='foods', null=True)

    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, null=True)
    qty_type = models.ForeignKey('QtyType', on_delete=models.CASCADE, null=True)
    food_category = models.ForeignKey('FoodCategory', on_delete=models.CASCADE, null=True)
    meal_time_types = models.ManyToManyField('MealTimeType', through='FoodAndMealTimeType')
    food_nutrition = models.ManyToManyField('FoodNutrition', through='FoodAndFoodNutrition')

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.slug = self.create_unique_slug()

        # if self.feature_image:
        #     super().save(*args, **kwargs)
        #     # Open the uploaded image using Pillow
        #     img = Image.open(self.feature_image.path)
        #     # Create an in-memory stream
        #     output = io.BytesIO()
        #     if img.mode in ("RGBA", "P"):
        #         # img = img.convert("RGB")
        #         # img = img.resize((int(img.width * 0.5), int(img.height * 0.5)))
        #         img.save(output, format='PNG', optimize=True, compress_level=9)
        #         # Seek to the beginning of the stream
        #         output.seek(0)
        #         # Save the compressed image to the same file
        #         with open(self.feature_image.path, 'wb') as f:
        #             f.write(output.read())
        #         # Call the parent save method again to update the object
        #         super().save(*args, **kwargs)
        #     else:
        #         # Set the quality to 60%
        #         img.save(output, format='JPEG', quality=60)
        #         # Seek to the beginning of the stream
        #         output.seek(0)
        #         # Save the compressed image to the same file
        #         with open(self.feature_image.path, 'wb') as f:
        #             f.write(output.read())
        #         # Call the parent save method again to update the object
        #         super().save(*args, **kwargs)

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

        if not Food.objects.filter(slug=slug).exists():
            return slug
        else:
            while True:
                suffix += 1
                temp = f"{slug}-{suffix}"
                if not Food.objects.filter(slug=temp).exists():
                    slug = temp
                    break
        return slug

    def calculate_rating(self):
        list = []
        ratings = self.foodrating_set.all()
        for rating in ratings:
            list.append(rating.ratings)
        list = [i for i in list if i is not None]
        average_rating = int(sum(list)) / int(len(list))
        self.rating = average_rating
        self.save()


    def has_favorite(self, user):
        if not user.is_anonymous:
            return self.favoritefood_set.filter(user=user).exists()
        return False

    def has_tasted(self, user):
        if not user.is_anonymous:
            return self.tastedfood_set.filter(user=user).exists()
        return False

    def add_or_remove_favorite(self, user):
        if self.has_favorite(user):
            self.favoritefood_set.filter(user=user).delete()
        else:
            FavoriteFood.objects.create(food=self, user=user)

    def add_or_remove_tasted_food(self, user):
        if self.has_tasted(user):
            self.tastedfood_set.filter(user=user).delete()
        else:
            TastedFood.objects.create(food=self, user=user)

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


class TastedFood(BaseModel):
    food = models.ForeignKey('Food', on_delete=models.CASCADE)
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)

    def __str__(self):
        return self.food.name


class FoodDraft(BaseModel):
    TIME_TYPE_OPTIONS = [
        ('min', 'min'),
        ('hrs', 'hrs')
    ]
    DRAFT_STATUS_OPTIONS = [
        ('update', 'Update'),
        ('create', 'Create')
    ]
    name = models.CharField(max_length=50)
    price = models.FloatField()
    description = models.TextField()
    making_time = models.PositiveIntegerField()
    making_time_type = models.CharField(choices=TIME_TYPE_OPTIONS, max_length=50)
    draft_status = models.CharField(choices=DRAFT_STATUS_OPTIONS, max_length=6, null=True)
    qty = models.PositiveIntegerField()
    is_approved = models.BooleanField(default=False)
    feature_image = models.ImageField(upload_to='foods_draft', null=True)

    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE, null=True)
    qty_type = models.ForeignKey('QtyType', on_delete=models.CASCADE)
    food_category = models.ForeignKey('FoodCategory', on_delete=models.CASCADE)
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE)
    food = models.ForeignKey('Food', on_delete=models.CASCADE, null=True)
    meal_time_types = models.ManyToManyField('MealTimeType', through='FoodAndMealTimeTypeDraft')
    food_nutrition = models.ManyToManyField('FoodNutrition', through='FoodAndFoodNutritionDraft')

    def __str__(self):
        return self.name


class FoodAndMealTimeTypeDraft(models.Model):
    food = models.ForeignKey('FoodDraft', on_delete=models.CASCADE)
    mealtimetype = models.ForeignKey('MealTimeType', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('food', 'mealtimetype')

    def __str__(self):
        return self.food.name


class FoodAndFoodNutritionDraft(BaseModel):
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

    food = models.ForeignKey('FoodDraft', on_delete=models.CASCADE)
    food_nutrition = models.ForeignKey('FoodNutrition', on_delete=models.CASCADE)
    value = models.FloatField(default=0)
    value_type = models.CharField(max_length=50, blank=True, choices=value_type_options)

    class Meta:
        unique_together = ('food', 'food_nutrition')

    def __str__(self):
        return self.food.name


class FoodAttachmentDraft(BaseModel):
    image = models.ImageField(upload_to='foods_draft')
    food = models.ForeignKey('FoodDraft', on_delete=models.CASCADE)

    def __str__(self):
        return self.food.name


class DeleteFoodDraft(BaseModel):
    delete_reason = models.TextField(blank=True)

    food = models.ForeignKey('Food', on_delete=models.CASCADE)
    user = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)
