from django.urls import path

from .views import (
    CartPageView,
    CartAddView,
    CartItemUpdateView,
    CartItemDeleteView,
    CartClearView,
    CheckoutView,
    OrderPageListView,
    OrderPageDetailView,
    OrderCancelView,
)


urlpatterns = [

    # корзина
    path(
        "cart/",
        CartPageView.as_view(),
        name="cart"
    ),

    path(
        "cart/add/",
        CartAddView.as_view(),
        name="cart_add"
    ),

    path(
        "cart/item/<int:item_id>/",
        CartItemUpdateView.as_view(),
        name="cart_item"
    ),

    path(
        "cart/item/<int:pk>/delete/",
        CartItemDeleteView.as_view(),
        name="cart_item_delete"
    ),

    path(
        "cart/clear/",
        CartClearView.as_view(),
        name="cart_clear"
    ),


    # оформление
    path(
        "checkout/",
        CheckoutView.as_view(),
        name="checkout"
    ),


    # заказы
    path(
        "my-orders/",
        OrderPageListView.as_view(),
        name="order_list"
    ),

    path(
        "order/<int:pk>/",
        OrderPageDetailView.as_view(),
        name="order_detail"
    ),

    path(
        "order/<int:pk>/cancel/",
        OrderCancelView.as_view(),
        name="order_cancel"
    ),

]