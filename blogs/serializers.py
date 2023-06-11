from rest_framework.serializers import ModelSerializer
from django.utils.html import strip_tags
from authentication.models import Account
from .models import Blog, BlogCustomSchema


class AuthorSerializer(ModelSerializer):
    class Meta:
        model = Account
        fields = ('id', 'get_full_name')


class BlogCreateSerializer(ModelSerializer):
    class Meta:
        model = Blog
        fields = ('title', 'feature_image', 'description', 'keywords', 'meta_description')


class BlogSerializer(ModelSerializer):
    author = AuthorSerializer()

    class Meta:
        model = Blog
        fields = (
            'id', 'slug', 'title', 'author', 'feature_image', 'description', 'pub_date')

class BlogCustomSchemaSerializer(ModelSerializer):
    class Meta:
        model = BlogCustomSchema
        fields = ('id', 'schema')


class BlogDetailSerializer(ModelSerializer):
    author = AuthorSerializer()
    custom_schema = BlogCustomSchemaSerializer(source='blogcustomschema_set', many=True)

    class Meta:
        model = Blog
        fields = (
            'id', 'slug', 'title', 'author', 'feature_image', 'description', 'keywords', 'meta_description', 'pub_date',
            'edited_at', 'updated_at', 'custom_schema')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['description'] = strip_tags(instance.description)
        return data


class RecentBlogSerializer(ModelSerializer):
    author = AuthorSerializer()

    class Meta:
        model = Blog
        fields = ('id', 'slug', 'title', 'author', 'feature_image', 'description', 'pub_date', 'updated_at')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['description'] = strip_tags(instance.description)[:80]
        return data
