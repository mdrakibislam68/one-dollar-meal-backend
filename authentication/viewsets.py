from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.db.models import Count
from django.shortcuts import get_object_or_404
from django.utils.encoding import force_bytes, force_text
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import status
from rest_framework.decorators import action, parser_classes
from rest_framework.parsers import FileUploadParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from authentication.serializers import (AccountSerializer,
                                        ChangePasswordSerializer,
                                        LoginSerializer,
                                        RegisterAccountActiveSerializer,
                                        ResetPasswordSendSerializer,
                                        ResetPasswordSerializer, RegisterSerializer, ProfileInfoSerializer,
                                        profile_avatarSerializer, FeaturedContributorsSerializer)
from foods.models import Food
from foods.serializers import ShortFoodListSerializer
from utilities.paginations import StandardResultsSetPagination
from utilities.serializers import EmptySerializer
from utilities.token_generator import reset_password_token_generator, account_active_token_generator
from utilities.viewsets import InitialModelViewSet
from .tasks import (send_account_activate_email, send_account_reset_password_email)

Account = get_user_model()


class AuthViewSets(InitialModelViewSet):
    queryset = []
    custom_pagination = StandardResultsSetPagination()

    def get_serializer_class(self):
        if self.action == 'register':
            return RegisterSerializer
        if self.action == 'change_password':
            return ChangePasswordSerializer
        elif self.action == 'login_view':
            return LoginSerializer
        elif self.action == 'register_account_active':
            return RegisterAccountActiveSerializer
        elif self.action == 'reset_password':
            return ResetPasswordSerializer
        elif self.action == 'reset_password_send':
            return ResetPasswordSendSerializer
        elif self.action == 'account':
            return AccountSerializer
        elif self.action == 'profile_info':
            return ProfileInfoSerializer
        elif self.action == 'profile_avatar':
            return profile_avatarSerializer
        return EmptySerializer

    def get_permissions(self):
        if self.action in ['login_view', 'reset_password_send', 'reset_password', 'register_account_active',
                           'public_single_user', 'user_public_wishlist_foods', 'user_public_tasted_foods',
                           'featured_contributors', 'register']:
            self.permission_classes = [AllowAny, ]
        return super(self.__class__, self).get_permissions()

    def list(self, request):

        return Response([
            'Auth API endpoints',
            {
                "Register": f"{request.build_absolute_uri()}register/",
                "Register Account Active": f"{request.build_absolute_uri()}register-account-active/",
                "Login": f"{request.build_absolute_uri()}login/",
                "Reset password send": f"{request.build_absolute_uri()}reset-password/send/",
                "Reset password": f"{request.build_absolute_uri()}reset-password/",
                "Change password": f"{request.build_absolute_uri()}change-password/",
                "Account": f"{request.build_absolute_uri()}account/",
                "profile_info": f"{request.build_absolute_uri()}profile_info/",
                "profile_avatar update": f"{request.build_absolute_uri()}profile_avatar/",
                "public_single_user": f"{request.build_absolute_uri()}public_single_user/<user_id>",
                "user_public_wishlist_foods": f"{request.build_absolute_uri()}public_single_user/wishlist_food/<user_id>",
                "user_public_tasted_foods": f"{request.build_absolute_uri()}public_single_user/tasted_food/<user_id>",
                "featured_contributors": f"{request.build_absolute_uri()}featured_contributors",
            }
        ])

    # complete
    @action(detail=False, methods=['POST'], name='User Register API', url_path='register')
    def register(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            user = Account.objects.get(email=serializer.data['email'])
            uidb64 = urlsafe_base64_encode(force_bytes(user.id))
            token = account_active_token_generator.make_token(user)
            context = {
                'url': f'{settings.FRONT_END_URL}/auth/activate?uuid={uidb64}&token={token}'
            }
            send_account_activate_email.delay(serializer.data['email'], context)
            return Response({'message': 'Your account has been successfully created!'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # completed
    @action(detail=False, methods=['POST'], name='Register Account Active API', url_path='register-account-active')
    def register_account_active(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user_id = force_text(urlsafe_base64_decode(serializer.data['uuid']))
            user = Account.objects.get(pk=user_id)
            user.is_active = True
            user.save()
            return Response({'message': 'Your account has been successfully activated!'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # complete
    @action(detail=False, methods=['POST'], name='Login Verify', url_path='login')
    def login_view(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = Account.objects.get(email=serializer.data['email'])
            refresh = RefreshToken.for_user(user)
            avatar = user.avatar.url if user.avatar else None
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': {
                    'id': user.id,
                    'first_name': str(user.first_name),
                    'last_name': str(user.last_name),
                    'email': str(user.email),
                    'avatar': avatar
                }
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['POST'], name='Reset Passwort Send', url_path='reset-password/send')
    def reset_password_send(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            try:
                user = Account.objects.get(email=serializer.data['email'])
                uidb64 = urlsafe_base64_encode(force_bytes(user.id))
                token = reset_password_token_generator.make_token(user)
                context = {
                    'url': f'{settings.FRONT_END_URL}/auth/reset-password?uuid={uidb64}&token={token}'
                }
                send_account_reset_password_email.delay(serializer.data['email'], context)
                return Response({'message': 'Reset password email send'})
            except Account.DoesNotExist:
                return Response({'message': 'Reset password email send'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # completed
    @action(detail=False, methods=['POST'], name='Reset Passwort', url_path='reset-password')
    def reset_password(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            id = force_text(urlsafe_base64_decode(serializer.data['uuid']))
            user = Account.objects.get(pk=id)
            user.password = make_password(serializer.data['password2'])
            user.save()
            return Response({'message': 'Your password has been reset successfully.'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['POST'], name='Change Password', detail=False, url_path='change-password')
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': self.request})
        serializer.is_valid(raise_exception=True)
        current_user = request.user
        current_user.set_password(serializer.validated_data['new_password'])
        current_user.save()

        return Response({'message': 'ok'}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['GET'], name='Auth User Account', url_path='account')
    def account(self, request):
        user = Account.objects.get(pk=request.user.id)
        serializer = self.get_serializer(user)
        return Response(serializer.data)

    @action(detail=False, methods=['GET', 'PUT'], name='Profile Info', url_path='profile_info')
    def profile_info(self, request):
        if request.method == 'GET':
            query = Account.objects.get(pk=request.user.id)
            serializer = self.get_serializer(query)
            return Response(serializer.data)
        if request.method == 'PUT':
            user = Account.objects.get(pk=request.user.id)
            serializer = self.get_serializer(user, request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            query = Account.objects.get(pk=request.user.id)
            serializer = self.get_serializer(query)
            return Response(serializer.data)

    @action(detail=False, methods=['GET', 'PUT'], name='Profile Avatar Change', url_path='profile_avatar')
    @parser_classes([FileUploadParser])
    def profile_avatar(self, request):
        if request.method == 'GET':
            query = Account.objects.get(pk=request.user.id)
            serializer = self.get_serializer(query)
            return Response(serializer.data)
        if request.method == 'PUT':
            query = Account.objects.get(pk=request.user.id)
            serializer = self.get_serializer(instance=query, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            query = Account.objects.get(pk=request.user.id)
            serializer = self.get_serializer(query)
            return Response(serializer.data)

    @action(detail=False, methods=['POST'], name='User Social Register', )
    def user_social_register(self, request):
        serializer = self.get_serializer(data=request.data, context={'request': self.request})
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        query = Account.objects.get(user__id=request.user.id)
        query.social_account_setup()
        serializer = ProfileInfoSerializer(query)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Public single user', url_path='public_single_user/(?P<user_id>[^/.]+)')
    def public_single_user(self, request, pk=None, user_id=None):
        user = get_object_or_404(Account, pk=user_id)
        return Response(user.activity_info())

    @action(detail=False, methods=['GET'], name='User public Wish List Foods',
            url_path='public_single_user/wishlist_food/(?P<user_id>[^/.]+)')
    def user_public_wishlist_foods(self, request, pk=None, user_id=None):
        user = get_object_or_404(Account, pk=user_id)
        queryset = Food.objects.filter(favoritefood__user_id=user_id, favoritefood__user__wishlist_public_visibility=True, status='published')
        food_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = ShortFoodListSerializer(food_page, many=True, context={'request': request})
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='User public Tasted Foods',
            url_path='public_single_user/tasted_food/(?P<user_id>[^/.]+)')
    def user_public_tasted_foods(self, request, pk=None, user_id=None):
        user = get_object_or_404(Account, pk=user_id)
        queryset = Food.objects.filter(tastedfood__user_id=user_id, tastedfood__user__tasted_items_public_visibility=True, status='published')
        food_page = self.custom_pagination.paginate_queryset(queryset, request)
        serializer = ShortFoodListSerializer(food_page, many=True, context={'request': request})
        return self.custom_pagination.get_paginated_response(serializer.data)

    @action(detail=False, methods=['GET'], name='Featured Contributors', url_path='featured_contributors')
    def featured_contributors(self, request):
        contributors = Account.objects.filter(is_active=True).annotate(
            total_rating=Count('foodrating', distinct=True) + Count('restaurantrating', distinct=True) * 2
        ).order_by('-total_rating')[:50]
        serializers = FeaturedContributorsSerializer(contributors, many=True)
        return Response(serializers.data)

    # test mail
    @action(detail=False, methods=['POST'], name='Test Mail', url_path='test_mail')
    def test_mail(self, request):
        send_mail(
            'Subject here',
            'Here is the message.',
            'from@noshquad.com',
            ['ahadlifes@gmail.com'],
        )
        return Response({'message': 'ok'}, status=status.HTTP_200_OK)