from django.utils.encoding import force_text
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from utilities.token_generator import (account_active_token_generator,
                                       reset_password_token_generator)
from django.contrib.auth.password_validation import validate_password

from django.contrib.auth import get_user_model
from .models import Account

Account = get_user_model()


class AdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ('id', 'username', 'email', 'first_name', 'last_name')


class AdminUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ('first_name', 'last_name')


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, attrs):
        try:
            user = Account.objects.get(email=attrs['email'])
            if not user.check_password(attrs['password']):
                raise Exception('Wrong password!')
        except Exception:
            raise serializers.ValidationError({"password": "Email or password is incorrect"})
        return attrs


class ResetPasswordSendSerializer(serializers.Serializer):
    email = serializers.EmailField()


# completed
class ResetPasswordSerializer(serializers.Serializer):
    uuid = serializers.CharField(required=True)
    token = serializers.CharField(required=True)
    password = serializers.CharField(required=True)
    password2 = serializers.CharField(required=True)

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password2": "Password do not match."})

        if attrs['uuid'] is not None and attrs['token'] is not None:
            user_id = force_text(urlsafe_base64_decode(attrs['uuid']))
            user = Account.objects.get(pk=user_id)
            if not reset_password_token_generator.check_token(user, attrs['token']):
                raise serializers.ValidationError({"non_field_errors": ["Given token or uuid has expired"]})
        return attrs


class AccountSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    email = serializers.CharField()
    groups = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field='name'
    )


# completed
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(required=True, validators=[validate_password])

    class Meta:
        model = Account
        fields = ('email', 'first_name', 'last_name', 'password', 'country', 'gender')

    def create(self, validated_data):
        user = Account.objects.create(
            is_active=False,
            email=validated_data['email'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            country=validated_data['country'],
            gender=validated_data['gender'],
        )

        user.set_password(validated_data['password'])
        user.save()
        return user


# completed
class RegisterAccountActiveSerializer(serializers.Serializer):
    uuid = serializers.CharField(required=True)
    token = serializers.CharField(required=True)

    def validate(self, attrs):
        if attrs['uuid'] is not None and attrs['token'] is not None:
            user_id = force_text(urlsafe_base64_decode(attrs['uuid']))
            user = Account.objects.get(pk=user_id)
            if not account_active_token_generator.check_token(user, attrs['token']):
                raise serializers.ValidationError({"non_field_errors": ["Given token or uuid has expired"]})
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField()
    new_password = serializers.CharField()
    new_password_confirmation = serializers.CharField()

    def validate_old_password(self, value):
        current_user = self.context['request'].user

        if not current_user.check_password(value):
            raise serializers.ValidationError('Old password do not match')

        return value

    def validate(self, attrs):
        new_password = attrs.get('new_password', None)
        new_password_confirmation = attrs.get('new_password_confirmation', None)

        if not new_password == new_password_confirmation:
            raise serializers.ValidationError({
                'new_password_confirmation': ['The New password confirmation field confirmation does not match']
            })

        return attrs
