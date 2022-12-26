from rest_framework.permissions import DjangoModelPermissions, BasePermission
from django.conf import settings


class CustomModelPermission(DjangoModelPermissions):
    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': [],
        'HEAD': [],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }


class CustomTokenPermission(BasePermission):
    def has_permission(self, request, view):
        if request.user and request.user.is_superuser:
            return bool(request.user and request.user.is_superuser)
        if request.method != 'POST':
            return False
        return request.headers.get('Token', None) == settings.Token
