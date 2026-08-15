from django.contrib.auth import get_user_model, login, logout
from django.views.generic import DetailView
from rest_framework import generics, permissions, status
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema

from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

from products.models import Category
from .serializers import (UserRegistrationSerializer, UserProfileSerializer,
                          ChangePasswordSerializer, CustomTokenObtainPairSerializer, LogoutSerializer)

User = get_user_model()

# RegisterView
@extend_schema(tags=["auth"])
class RegisterView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = (permissions.AllowAny, )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': 'Регистрация успешна !',
            'user': UserProfileSerializer(user).data,
            'token': {
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            }
        },
            status=status.HTTP_201_CREATED)


# LoginView
@extend_schema(tags=["auth"])
class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

# LogoutView
@extend_schema(tags=['auth'])
class LogoutView(GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = (permissions.IsAuthenticated, )

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            refresh_token = serializer.validated_data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response(
                {"message": "Вы успешно вышли!"},
                status=status.HTTP_200_OK,
            )

        except Exception:
            return Response(
                {"message": "Неверный token!"},
                status=status.HTTP_400_BAD_REQUEST,
            )

# ProfileView
@extend_schema(tags=['auth'])
class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = (permissions.IsAuthenticated, )

    def get_object(self):
        return self.request.user

# ChangePasswordView

@extend_schema(tags=['auth'])
class ChangePasswordView(GenericAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = (permissions.IsAuthenticated, )

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        return Response({'message': 'Пароль успешно изменен !'}, status=status.HTTP_200_OK)


class LoginPageView(View):

    def get(self, request):
        form = AuthenticationForm()
        return render(request, "accounts/login.html", {"form": form})

    def post(self, request):
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, "Вы успешно вошли.")
            return redirect("home")

        return render(request, "accounts/login.html", {"form": form})


class RegisterPageView(View):

    def get(self, request):
        return render(request, "accounts/register.html")

    def post(self, request):

        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Пароли не совпадают.")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Пользователь уже существует.")
            return redirect("register")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
        )

        login(request, user)

        messages.success(request, "Регистрация прошла успешно.")

        return redirect("home")


class LogoutPageView(View):

    def get(self, request):
        logout(request)
        messages.success(request, "Вы вышли из аккаунта.")
        return redirect("home")


class ProfilePageView(LoginRequiredMixin, View):

    login_url = "login"

    def get(self, request):
        return render(
            request,
            "accounts/profile.html",
            {"user": request.user},
        )

class CategoryCatalogDetailView(DetailView):
    model = Category
    template_name = "products/category_detail_page.html"
    context_object_name = "category"

    slug_field = "slug"
    slug_url_kwarg = "slug"