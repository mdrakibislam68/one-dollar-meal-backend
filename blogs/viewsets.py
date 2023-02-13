from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.viewsets import ModelViewSet

from utilities.paginations import StandardResultsSetPagination
from .models import Blog


class BlogViewset(ModelViewSet):
    custom_pagination = StandardResultsSetPagination()

    def get_queryset(self):
        return Blog.objects.all()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            self.permission_classes = [AllowAny]
        elif self.action in ['destroy', 'create', 'update']:
            self.permission_classes = [IsAdminUser]
        return super(self.__class__, self).get_permissions()

    def get_serializer_class(self):
        pass
