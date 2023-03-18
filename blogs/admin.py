from django.contrib import admin
from django.forms import ModelForm
from .models import Blog


# Register your models here.
class BlogAdmin(admin.ModelAdmin):
    list_display = ('title',)
    search_fields = ('title',)
    ordering = ('-pub_date',)


admin.site.register(Blog, BlogAdmin)
