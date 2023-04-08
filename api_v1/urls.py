from django.urls import path, include
from rest_framework import routers

from authentication.views import GoogleLogin, FacebookLogin, TwitterLogin
from authentication.viewsets import AuthViewSets
from blogs.viewsets import BlogViewset
from foods.viewsets import FoodsViewSet, FoodsDraftViewSet
from locations.viewsets import LocationViewSet
from ratings.viewsets import RatingViewSet
from restaurants.viewsets import RestaurantViewSets, RestaurantDraftViewSets
from api_v1.viewsets import SSRPageViewSet

router = routers.DefaultRouter()
router.register(r'auth', AuthViewSets, basename="auth")
router.register(r'restaurants', RestaurantViewSets, basename="restaurant")
router.register(r'restaurants_drafts', RestaurantDraftViewSets, basename="restaurants_drafts")
router.register(r'foods', FoodsViewSet, basename="foods")
router.register(r'foods_drafts', FoodsDraftViewSet, basename="foods_drafts")
router.register(r'locations', LocationViewSet, basename="locations")
router.register(r'ratings', RatingViewSet, basename="ratings")
router.register(r'blogs', BlogViewset, basename="blogs")
router.register(r'ssr_pages', SSRPageViewSet, basename="ssr_pages")

urlpatterns = [
    path('', include(router.urls)),
    path('rest-auth/', include('rest_framework.urls')),
    path('auth-social-login/google/', GoogleLogin.as_view(), name='google-auth'),
    path('auth-social-login/facebook/', FacebookLogin.as_view(), name='facebook-auth'),
    path('auth-social-login/twitter/', TwitterLogin.as_view(), name='twitter-auth'),
]
