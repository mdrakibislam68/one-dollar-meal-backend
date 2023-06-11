from django.contrib import admin
from .models import Blog, BlogAttachment, BlogCustomSchema


# Register your models here.
class BlogAttachmentTabularInline(admin.TabularInline):
    model = BlogAttachment
    extra = 0

class BlogCustomSchemaTabularInline(admin.TabularInline):
    model = BlogCustomSchema
    extra = 0


class BlogAdmin(admin.ModelAdmin):
    list_display = ('title',)
    search_fields = ('title',)
    ordering = ('-pub_date',)
    inlines = [BlogAttachmentTabularInline, BlogCustomSchemaTabularInline]

admin.site.register(Blog, BlogAdmin)
