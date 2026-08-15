from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView, DetailView

from rest_framework import generics, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from drf_spectacular.utils import extend_schema

from .models import Category, Product, Review, Wishlist

from .serializers import (
    CategorySerializer,
    ProductListSerializer,
    ProductDetailSerializer,
    ReviewSerializer,
    WishlistSerializer
)

from .filters import ProductFilter


# =========================
# API CATEGORY
# =========================

@extend_schema(tags=["products"])
class CategoryListView(generics.ListAPIView):

    serializer_class = CategorySerializer
    permission_classes = (permissions.AllowAny,)

    queryset = Category.objects.filter(
        is_active=True,
        parent=None
    ).prefetch_related(
        "children",
        "products"
    )

    pagination_class = None



@extend_schema(tags=["products"])
class CategoryDetailView(generics.RetrieveAPIView):

    serializer_class = CategorySerializer
    permission_classes = (permissions.AllowAny,)

    queryset = Category.objects.filter(
        is_active=True
    )

    lookup_field = "slug"



# =========================
# PRODUCTS API
# =========================

@extend_schema(tags=["products"])
class ProductViewSet(viewsets.ReadOnlyModelViewSet):

    permission_classes = (
        permissions.AllowAny,
    )

    filter_backends = (
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    )

    filterset_class = ProductFilter

    search_fields = (
        "name",
        "description",
        "category__name",
    )

    ordering_fields = (
        "price",
        "created_at",
        "name",
    )

    ordering = (
        "created_at",
    )


    def get_queryset(self):

        return Product.objects.filter(
            is_active=True
        ).select_related(
            "category"
        ).prefetch_related(
            "images",
            "reviews"
        )


    def get_serializer_class(self):

        if self.action == "retrieve":
            return ProductDetailSerializer

        return ProductListSerializer



# =========================
# REVIEWS
# =========================

@extend_schema(tags=["reviews"])
class ReviewCreateView(generics.CreateAPIView):

    serializer_class = ReviewSerializer
    permission_classes = (
        permissions.IsAuthenticated,
    )


    def perform_create(self, serializer):

        product = get_object_or_404(
            Product,
            pk=self.kwargs["product_pk"]
        )

        serializer.save(
            user=self.request.user,
            product=product
        )



@extend_schema(tags=["reviews"])
class ReviewDetailView(
    generics.RetrieveUpdateDestroyAPIView
):

    serializer_class = ReviewSerializer

    permission_classes = (
        permissions.IsAuthenticated,
    )


    def get_queryset(self):

        return Review.objects.filter(
            user=self.request.user
        )



# =========================
# WISHLIST
# =========================

@extend_schema(tags=["wishlist"])
class WishlistView(
    generics.ListCreateAPIView
):

    serializer_class = WishlistSerializer

    permission_classes = (
        permissions.IsAuthenticated,
    )


    def get_queryset(self):

        return Wishlist.objects.filter(
            user=self.request.user
        )



@extend_schema(tags=["wishlist"])
class WishlistDeleteView(
    generics.DestroyAPIView
):

    serializer_class = WishlistSerializer

    permission_classes = (
        permissions.IsAuthenticated,
    )


    def get_queryset(self):

        return Wishlist.objects.filter(
            user=self.request.user
        )



# =========================
# HTML PAGES
# =========================


class ProductListView(ListView):

    model = Product

    template_name = (
        "products/product_list.html"
    )

    context_object_name = "products"


    def get_queryset(self):

        return Product.objects.filter(
            is_active=True
        )



class ProductPageDetailView(DetailView):

    model = Product

    template_name = (
        "products/product_detail.html"
    )

    context_object_name = "product"


    def get_queryset(self):

        return Product.objects.filter(
            is_active=True
        ).select_related(
            "category"
        ).prefetch_related(
            "images",
            "reviews"
        )



class SearchView(ListView):

    model = Product

    template_name = (
        "products/search.html"
    )

    context_object_name = "products"


    def get_queryset(self):

        query = self.request.GET.get(
            "q",
            ""
        )

        return Product.objects.filter(
            name__icontains=query
        )

    # =========================
    # WISHLIST PAGE
    # =========================

class WishlistPageView(LoginRequiredMixin, View):

    def get(self, request):

        wishlist = Wishlist.objects.filter(
            user=request.user
        ).select_related(
            "product"
        ).prefetch_related(
            "product__images"
        )

        return render(
            request,
            "products/wishlist.html",
            {
                "wishlist": wishlist
            }
        )

class WishlistAddPageView(LoginRequiredMixin, View):

    def post(self, request, pk):
        product = get_object_or_404(
            Product,
            id=pk
        )

        Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )

        return redirect(
            "wishlist"
        )

class WishlistDeletePageView(LoginRequiredMixin, View):

    def post(self, request, pk):
        wishlist_item = get_object_or_404(
            Wishlist,
            id=pk,
            user=request.user
        )

        wishlist_item.delete()

        return redirect(
            "wishlist"
        )

class CategoryPageDetailView(View):

    def get(self, request, slug):

        category = get_object_or_404(
            Category,
            slug=slug
        )

        products = category.products.all()

        return render(
            request,
            "products/category_detail_page.html",
            {
                "category": category,
                "products": products
            }
        )