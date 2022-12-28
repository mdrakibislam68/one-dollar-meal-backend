from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from restaurants.models import Restaurant, RestaurantFeature, RestaurantPaymentMethod
from restaurants.serializers import RestaurantCreateSerializer, RestaurantSerializer, RestaurantFeatureSerializer, \
    RestaurantPaymentMethodSerializer


class RestaurantViewSets(ModelViewSet):

    def get_serializer_class(self):
        if self.action in ['create']:
            return RestaurantCreateSerializer
        elif self.action in ['list', 'retrieve', 'owner_restaurant_list', 'owner_restaurant_detail']:
            return RestaurantSerializer
        return RestaurantSerializer

    def get_queryset(self):
        if self.action in ['list']:
            return Restaurant.objects.filter(is_approved=True)
        elif self.action == 'owner_restaurant_list':
            user = self.request.user
            return Restaurant.objects.filter(user=user, is_approved=True)
        return Restaurant.objects.filter(is_approved=True)

    def get_permissions(self):
        print(self.action)
        if self.action in ['list']:
            self.permission_classes = [AllowAny, ]
        return super(self.__class__, self).get_permissions()

    @action(detail=False, methods=['GET'], name='Owner Restaurant list', url_path='owner-restaurant-list')
    def owner_restaurant_list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        try:
            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception:
            return Response({'message': 'You have no restaurant'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['GET'], name='Owner Restaurant list',
            url_path=r'owner-restaurant-list/(?P<pk>[^/.]+)')
    def owner_restaurant_detail(self, request, pk=None):
        user = request.user
        query = Restaurant.objects.filter(user=user, pk=pk).first()
        if query is not None:
            serializer = self.get_serializer(query)
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response({'message': 'No restaurant found!'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'], name='Restaurant Feature list', url_path='restaurant-feature')
    def restaurant_feature(self, request):
        queryset = RestaurantFeature.objects.all()
        serializer = RestaurantFeatureSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], name='Restaurant Payment Method list', url_path='restaurant-payment-method')
    def restaurant_payment_method(self, request):
        queryset = RestaurantPaymentMethod.objects.all()
        serializer = RestaurantPaymentMethodSerializer(queryset, many=True)
        return Response(serializer.data)
