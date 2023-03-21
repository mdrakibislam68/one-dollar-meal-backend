from django.conf import settings
from django.utils.encoding import force_text
from django.utils.http import urlsafe_base64_decode
from django.utils.module_loading import import_string
from rest_framework import serializers

from foods.models import Food
from utilities.token_generator import (account_active_token_generator,
                                       reset_password_token_generator)
from django.contrib.auth.password_validation import validate_password

from django.contrib.auth import get_user_model
from PIL import Image
import io
import os
from rest_framework.exceptions import ValidationError
from django.core.files.uploadedfile import InMemoryUploadedFile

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
            user = Account.objects.get(email=attrs['email'], is_active=True)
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


# completed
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


class ProfileInfoSerializer(serializers.ModelSerializer):
    # new_password = serializers.CharField(validators=[validate_password], allow_null=True, write_only=True)
    # password = serializers.CharField(write_only=True, allow_null=True)

    class Meta:
        model = Account
        fields = ('email', 'first_name', 'last_name', 'country', 'state', 'city', 'gender', 'address', 'about', 'avatar',
                  'wishlist_public_visibility', 'tasted_items_public_visibility')

    def validate_avatar(self, value):
        """
        Compresses the image and returns a new InMemoryUploadedFile object
        """

        if value:

            if value.size >= 4194304:
                raise ValidationError("File size too big!")
            else:
                img = Image.open(value)

                # Image watermark
                width, height = img.size

                # calculating logo size based on the main image
                logo_width = (60 / 100) * width
                logo_height = logo_width / 1.96

                logo_path = os.path.join(os.path.dirname(__file__), 'logo.png')
                img_logo = Image.open(logo_path)

                img_logo = img_logo.resize(
                    (int(logo_width), int(logo_height))
                )

                # Calculating the coordinates to center the logo
                x = int((width - logo_width) // 2)
                y = int((height - logo_height) // 2)

                img.paste(img_logo, (x, y), img_logo)

                output = io.BytesIO()

                if img.mode in ("RGBA", "P"):
                    img.save(output, format='PNG', optimize=True, compress_level=9)
                else:
                    img.save(output, format='JPEG', quality=60)
                output.seek(0)

                if img.mode in ("RGBA", "P"):
                    compressed_image_file = InMemoryUploadedFile(
                        output,
                        'ImageField',
                        value.name,
                        'image/PNG',
                        output.tell(),
                        None
                    )
                else:
                    compressed_image_file = InMemoryUploadedFile(
                        output,
                        'ImageField',
                        value.name,
                        'image/jpeg',
                        output.tell(),
                        None
                    )
                return compressed_image_file

    def update(self, instance, validated_data):
        user = Account.objects.get(id=instance.id)
        if validated_data.get('first_name') is not None:
            user.first_name = validated_data.get('first_name')
        if validated_data.get('email') is not None:
            user.email = validated_data.get('email')
        if validated_data.get('last_name') is not None:
            user.last_name = validated_data.get('last_name')
        if validated_data.get('country') is not None:
            user.country = validated_data.get('country')
        if validated_data.get('city') is not None:
            user.city = validated_data.get('city')
        if validated_data.get('gender') is not None:
            user.gender = validated_data.get('gender')
        if validated_data.get('avatar') is not None:
            user.avatar = validated_data.get('avatar')
        if validated_data.get('state') is not None:
            user.state = validated_data.get('state')
        if validated_data.get('address') is not None:
            user.address = validated_data.get('address')
        if validated_data.get('about') is not None:
            user.about = validated_data.get('about')
        if validated_data.get('wishlist_public_visibility') is not None:
            user.wishlist_public_visibility = validated_data.get('wishlist_public_visibility')
        if validated_data.get('tasted_items_public_visibility') is not None:
            user.tasted_items_public_visibility = validated_data.get('tasted_items_public_visibility')
        # if validated_data.get('password') and validated_data.get('new_password') is not None:
        #     if not validated_data.get('password') == validated_data.get('new_password'):
        #         raise serializers.ValidationError({
        #             'new_password_confirmation': ['The New password confirmation field confirmation does not match']
        #         })
        #     user.set_password(validated_data.get('new_password'))
        user.save()
        return instance


class profile_avatarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ('avatar',)

    def validate_avatar(self, value):
        """
        Compresses the image and returns a new InMemoryUploadedFile object
        """

        if value:

            if value.size >= 4194304:
                raise ValidationError("File size too big!")
            else:
                img = Image.open(value)

                # Image watermark
                width, height = img.size

                # calculating logo size based on the main image
                logo_width = (60 / 100) * width
                logo_height = logo_width / 1.96

                logo_path = os.path.join(os.path.dirname(__file__), 'logo.png')
                img_logo = Image.open(logo_path)

                img_logo = img_logo.resize(
                    (int(logo_width), int(logo_height))
                )

                # Calculating the coordinates to center the logo
                x = int((width - logo_width) // 2)
                y = int((height - logo_height) // 2)

                img.paste(img_logo, (x, y), img_logo)

                output = io.BytesIO()

                if img.mode in ("RGBA", "P"):
                    img.save(output, format='PNG', optimize=True, compress_level=9)
                else:
                    img.save(output, format='JPEG', quality=60)
                output.seek(0)

                if img.mode in ("RGBA", "P"):
                    compressed_image_file = InMemoryUploadedFile(
                        output,
                        'ImageField',
                        value.name,
                        'image/PNG',
                        output.tell(),
                        None
                    )
                else:
                    compressed_image_file = InMemoryUploadedFile(
                        output,
                        'ImageField',
                        value.name,
                        'image/jpeg',
                        output.tell(),
                        None
                    )
                return compressed_image_file

    def get_avatar(self, instance):
        request = self.context['request']
        return request.build_absolute_uri(instance.avatar.url)



# completed
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(required=True, validators=[validate_password])

    class Meta:
        model = Account
        fields = ('email', 'first_name', 'last_name', 'password', 'gender')


    def create(self, validated_data):
        user = Account.objects.create(
            is_active=False,
            has_restaurants=True,
            email=validated_data['email'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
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


# completed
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


class UserPublicWishlistFoodSerializer(serializers.ModelSerializer):
    favorite = serializers.SerializerMethodField()

    class Meta:
        model = Food
        fields = (
            'id', 'name', 'price', 'favorite', 'feature_image', 'making_time', 'making_time_type', 'qty',
            'description'
        )

    def get_favorite(self, obj):
        return obj.has_favorite(self.context['request'].user)


class FeaturedContributorsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ('id', 'avatar', 'get_full_name')


class UserTokenLoginResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ('id', 'first_name', 'last_name', 'email', 'avatar')


class ModifiedJWTSerializer(serializers.Serializer):
    """
    Serializer for JWT authentication.
    """
    access = serializers.CharField(source='access_token')
    refresh = serializers.CharField(source='refresh_token')
    user = serializers.SerializerMethodField()

    def get_user(self, obj):
        user_data = UserTokenLoginResponseSerializer(obj['user'], context=self.context).data
        return user_data
