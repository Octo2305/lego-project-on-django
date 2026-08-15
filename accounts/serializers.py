from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone', 'birth_date', 'password', 'password2')

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password': 'Пароли не совпадают !'})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'phone', 'birth_date', 'address', 'avatar', 'created_at')
        read_only_fields = ('id', 'username', 'created_at')

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Старый пароль введен неправильно !')
        return value


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['email'] = user.email
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserProfileSerializer(self.user).data
        return data

class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


# # {
#     "username": "azamat",
#     "password": "Proweb2233@"
# # }

# access token
# refresh token


# {
#       "access" : "alwkhefiulsehgfipuh973259ru2398fgh3h9234q09f",
#       "refresh" : "alwkhefiulsehgfipuh973259ru2398fgh3h9234q09f",
#       "username": "azamat",
#       "email": "azamat@gmail.com"
# }

# {
#   "id": 1,
#   "username": "azamat",
#   "email": "azamat@gmail.com",
#   "first_name": "Azamat",
#   "last_name": "Yaxyoyev",
#   "phone": "+998901234567",
#   "birth_date": "2000-01-01",
#   "address": "Tashkent",
#   "avatar": null,
#   "created_at": "2026-06-22T10:00:00Z"
# }


# {
#   "refresh": "refresh_token_here",
#   "access": "access_token_here",
#   "user": {
#     "id": 1,
#     "username": "azamat",
#     "email": "azamat@gmail.com",
#     "first_name": "Azamat",
#     "last_name": "Yaxyoyev",
#     "phone": "+998901234567",
#     "birth_date": "2000-01-01",
#     "address": "Tashkent",
#     "avatar": null,
#     "created_at": "2026-06-22T10:00:00Z"
#   }
# }


# Пользователь вводит username/password
#         ↓
# CustomTokenObtainPairSerializer
#         ↓
# super().validate(attrs)
#         ↓
# Проверяется username/password
#         ↓
# Создаются access и refresh token
#         ↓
# data['user'] = UserProfileSerializer(self.user).data
#         ↓
# В ответ добавляются данные пользователя
#         ↓
# Frontend получает token + user info