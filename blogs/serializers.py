from rest_framework.serializers import ModelSerializer

from authentication.models import Account
from .models import Blog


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
            'id', 'slug', 'title', 'author', 'feature_image', 'description', 'keywords', 'meta_description', 'pub_date',
            'edited_at', 'updated_at')


class RecentBlogSerializer(ModelSerializer):
    author = AuthorSerializer()

    class Meta:
        model = Blog
        fields = ('id', 'slug', 'title', 'author', 'feature_image', 'meta_description', 'pub_date')
