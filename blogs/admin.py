from django.contrib import admin
from django.forms import ModelForm
from .models import Blog


# Register your models here.


class BlogForm(ModelForm):
    class Meta:
        model = Blog
        exclude = ('slug', 'author')


class BlogAdmin(admin.ModelAdmin):
    form = BlogForm


admin.site.register(Blog, BlogAdmin)
