from django.contrib.auth.models import User
from django.db.models import Q
from allauth.socialaccount.models import SocialAccount
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter


class SocialAuthAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        try:
            if sociallogin.user.email:
                user = User.objects.get(email=sociallogin.user.email)
                if user:
                    if SocialAccount.objects.filter(Q(user_id=user.id) & Q(provider='google') | Q(provider='facebook')).count() == 0:
                        sociallogin.connect(request, user)

        # Create a response object
        except User.DoesNotExist:
            pass
