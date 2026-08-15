from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import WishlistPageView, WishlistAddPageView, WishlistDeletePageView, CategoryPageDetailView

from .views import (
    ProductListView,
    ProductPageDetailView,
    SearchView,

    CategoryListView,
    CategoryDetailView,

    ReviewCreateView,
    ReviewDetailView,

    WishlistView,
    WishlistDeleteView,

    ProductViewSet,
)


router = DefaultRouter()
router.register(
    "api",
    ProductViewSet,
    basename="products"
)



urlpatterns = [

    # API
    path("", include(router.urls)),


    # HTML страницы

    path(
        "catalog/",
        ProductListView.as_view(),
        name="products"
    ),

    path(
        "product/<int:pk>/",
        ProductPageDetailView.as_view(),
        name="product_detail"
    ),


    path(
        "search/",
        SearchView.as_view(),
        name="search_url"
    ),


    # категории API

    path(
        "categories/",
        CategoryListView.as_view(),
        name="category_list"
    ),

    path(
        "categories/<slug:slug>/",
        CategoryDetailView.as_view(),
        name="category_detail"
    ),


    # отзывы

    path(
        "product/<int:product_pk>/reviews/create/",
        ReviewCreateView.as_view(),
        name="review_create"
    ),

    path(
        "reviews/<int:pk>/",
        ReviewDetailView.as_view(),
        name="review_detail"
    ),

    # избранное

    path(
        "wishlist/",
        WishlistPageView.as_view(),
        name="wishlist"
    ),

    path(
        "wishlist/add/<int:pk>/",
        WishlistAddPageView.as_view(),
        name="wishlist_add"
    ),

    path(
        "wishlist/delete/<int:pk>/",
        WishlistDeletePageView.as_view(),
        name="wishlist_delete"
    ),
    path(
        "category/<slug:slug>/",
        CategoryPageDetailView.as_view(),
        name="category_page_detail"
    ),

]

# octo2305


