from django.db import models

from authentication.models import Account
from utilities.base_models import BaseModel


# Create your models here.
class Blog(BaseModel):
    title = models.CharField(max_length=100)
    author = models.ForeignKey('authentication.Account', on_delete=models.CASCADE)
    feature_image=models.ImageField(upload_to='blogs', null=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField()
    pub_date = models.DateTimeField(auto_now_add=True)
    edited_at = models.DateTimeField(auto_now=True)
    keywords = models.CharField(max_length=220)
    meta_description = models.TextField()

    def __str__(self):
        return self.title
