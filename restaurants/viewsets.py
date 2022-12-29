from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from restaurants.models import Restaurant, RestaurantFeature, RestaurantPaymentMethod
from restaurants.serializers import RestaurantCreateSerializer, RestaurantSerializer, RestaurantFeatureSerializer, \
    RestaurantPaymentMethodSerializer, RestaurantUpdateSerializer


class RestaurantViewSets(ModelViewSet):
    def get_serializer_class(self):
        if self.action in ['create']:
            return RestaurantCreateSerializer
        elif self.action in ['list', 'retrieve', 'owner_restaurant_list']:
            return RestaurantSerializer
        elif self.action in ['update', 'owner_restaurant_detail']:
            return RestaurantUpdateSerializer
        return RestaurantSerializer

    def get_queryset(self):
        if self.action in ['list']:
            return Restaurant.objects.filter(is_approved=True)
        elif self.action in ['owner_restaurant_list', 'owner_restaurant_detail']:
            user = self.request.user
            return Restaurant.objects.filter(user=user, is_approved=True)
        return Restaurant.objects.filter(is_approved=True)

    def get_permissions(self):
        if self.action in ['list']:
            self.permission_classes = [AllowAny, ]
        elif self.action in ['destroy']:
            self.permission_classes = [IsAdminUser]
        return super(self.__class__, self).get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    @action(detail=False, methods=['GET'], name='Owner Restaurant list', url_path='owner-list')
    def owner_restaurant_list(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_queryset(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['GET', 'PUT'], name='Owner Restaurant Details',
            url_path=r'owner-detail')
    def owner_restaurant_detail(self, request, pk=None):
        query = self.get_object()
        if request.method == 'GET':
            serializer = RestaurantSerializer(query)
            return Response(serializer.data, status=status.HTTP_200_OK)
        elif request.method == 'PUT':
            serializer = RestaurantUpdateSerializer(query, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            query = self.get_object()
            serializer = RestaurantSerializer(query)
            return Response(serializer.data)
        return Response({'message': 'No restaurant found!'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['GET'], name='Restaurant Feature list', url_path='restaurant-feature')
    def restaurant_feature(self, request):
        queryset = RestaurantFeature.objects.all()
        serializer = RestaurantFeatureSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], name='Restaurant Payment Method list', url_path='restaurant-payment-method')
    def restaurant_payment_method(self, request):
        queryset = RestaurantPaymentMethod.objects.all()
        serializer = RestaurantPaymentMethodSerializer(queryset, many=True)
        return Response(serializer.data)
