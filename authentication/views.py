from allauth.socialaccount.providers.facebook.views import FacebookOAuth2Adapter
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from dj_rest_auth.registration.views import SocialLoginView
from django.conf import settings
from django.shortcuts import render


# Create your views here.
class GoogleLogin(SocialLoginView):
    authentication_classes = []  # disables authentication
    adapter_class = GoogleOAuth2Adapter
    callback_url = f'{settings.FRONT_END_URL}/login'
    client_class = OAuth2Client


class FacebookLogin(SocialLoginView):
    authentication_classes = []  # disables authentication
    adapter_class = FacebookOAuth2Adapter
    callback_url = f'{settings.FRONT_END_URL}/login'
    client_class = OAuth2Client
