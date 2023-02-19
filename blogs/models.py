from django.db import models
import re
from django.utils.text import slugify
from django.db import models
from tinymce.models import HTMLField

from authentication.models import Account
from utilities.base_models import BaseModel


# Create your models here.
class Blog(BaseModel):
    title = models.CharField(max_length=100)
    author = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)
    feature_image = models.ImageField(upload_to='blogs', null=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = HTMLField()
    pub_date = models.DateTimeField(auto_now_add=True)
    edited_at = models.DateTimeField(auto_now=True)
    keywords = models.CharField(max_length=220)
    meta_description = models.TextField()


    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.slug = self.create_unique_slug(self.title)
        super(Blog, self).save(*args, **kwargs)

    def create_unique_slug(self, title, suffix=0):
        original_slug = slug = slugify(title)
        while Blog.objects.filter(slug=slug).exists():
            suffix += 1
            slug = f"{original_slug}-{suffix}"
        return slug
