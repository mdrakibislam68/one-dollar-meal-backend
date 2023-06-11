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
        if self.slug is None:
            self.slug = self.create_unique_slug()
        super(Blog, self).save(*args, **kwargs)

    def create_unique_slug(self):
        suffix = 0
        slug = slugify(self.title)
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

        if not Blog.objects.filter(slug=slug).exists():
            return slug
        while True:
            suffix += 1
            temp = f"{slug}-{suffix}"
            if not Blog.objects.filter(slug=temp).exists():
                slug = temp
                break
        return slug


class BlogAttachment(BaseModel):
    blog = models.ForeignKey('blogs.Blog', on_delete=models.CASCADE)
    attachment = models.FileField(upload_to='blog_attachments')

    def __str__(self):
        return self.attachment.name

    def save(self, *args, **kwargs):
        super(BlogAttachment, self).save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        self.attachment.delete()
        super(BlogAttachment, self).delete(*args, **kwargs)


class BlogCustomSchema(models.Model):
    blog = models.ForeignKey('blogs.Blog', on_delete=models.CASCADE)
    schema = models.JSONField()

    def __str__(self):
        return self.blog.title