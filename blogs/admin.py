from django.contrib import admin
from django.forms import ModelForm
from .models import Blog


# Register your models here.


class BlogForm(ModelForm):
    class Meta:
        model = Blog
        exclude = ('slug',)


class BlogAdmin(admin.ModelAdmin):
    form = BlogForm
    list_display = ('title',)
    search_fields = ('title',)
    ordering = ('-pub_date',)


admin.site.register(Blog, BlogAdmin)
