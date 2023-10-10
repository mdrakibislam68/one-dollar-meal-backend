from rest_framework.generics import get_object_or_404
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from utilities.paginations import StandardResultsSetPagination
from .models import Blog
from .serializers import (BlogSerializer, BlogCreateSerializer, RecentBlogSerializer, BlogDetailSerializer,
                          PreviousNextBlogSerializer)


class BlogViewset(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()
    pagination_class = StandardResultsSetPagination
    filter_backends = (DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter)
    ordering_fields = ('updated_at',)
    lookup_field = 'slug'
    http_method_names = ['get']

    def get_queryset(self):
        return Blog.objects.all()

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'home_page_blog', 'recent']:
            self.permission_classes = [AllowAny]
        elif self.action in ['destroy', 'create', 'update']:
            self.permission_classes = [IsAdminUser]
        return super(self.__class__, self).get_permissions()

    def get_serializer_class(self):
        if self.action == 'create':
            return BlogCreateSerializer
        elif self.action in ['recent', 'list']:
            return RecentBlogSerializer
        elif self.action == 'retrieve':
            return BlogDetailSerializer
        return BlogSerializer

    def get_object(self):
        queryset = self.get_queryset()
        obj = get_object_or_404(queryset, slug=self.kwargs.get('slug'))
        return obj

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(author=request.user)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        previous_post = Blog.objects.filter(pub_date__lt=instance.pub_date).order_by('-pub_date').first()
        next_post = Blog.objects.filter(pub_date__gt=instance.pub_date).order_by('pub_date').first()

        current_post_serializer = self.get_serializer(instance)

        previous_post_data = PreviousNextBlogSerializer(previous_post).data if previous_post else None
        current_post_data = current_post_serializer.data
        next_post_data = PreviousNextBlogSerializer(next_post).data if next_post else None
        response_data = {
            'current_post': current_post_data,
            'previous_post': previous_post_data,
            'next_post': next_post_data,
        }
        return Response(response_data)

    @action(detail=False, methods=['GET'], name='Home page blog', url_path='home-page-blog')
    def home_page_blog(self, request):
        queryset = Blog.objects.all()[:4]
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Recent articles', url_path='recent')
    def recent(self, request):
        queryset = Blog.objects.all()[:4]
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
