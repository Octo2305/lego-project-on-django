from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db import transaction

from products.models import Product
from .models import Cart, CartItem, Order, OrderItem
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin

from .models import Cart, CartItem, Order

# ==========================
# КОРЗИНА
# ==========================


class CartPageView(LoginRequiredMixin, View):

    def get(self, request):

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        return render(
            request,
            "orders/cart.html",
            {
                "cart": cart
            }
        )

class CartItemUpdateView(LoginRequiredMixin, View):

    def post(self, request, item_id):

        item = get_object_or_404(
            CartItem,
            id=item_id,
            cart__user=request.user
        )

        quantity = int(
            request.POST.get("quantity", 1)
        )

        if quantity > 0:
            item.quantity = quantity
            item.save()

        return redirect("cart")


class CartAddView(LoginRequiredMixin, View):

    def post(self, request):

        product_id = request.POST.get("product_id")
        quantity = int(request.POST.get("quantity", 1))


        product = get_object_or_404(
            Product,
            id=product_id,
            is_active=True
        )


        cart, created = Cart.objects.get_or_create(
            user=request.user
        )


        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product
        )


        if created:
            item.quantity = quantity
        else:
            item.quantity += quantity


        if item.quantity > product.stock:
            item.quantity = product.stock


        item.save()


        messages.success(
            request,
            "Товар добавлен в корзину"
        )


        return redirect("cart")



class CartItemDeleteView(LoginRequiredMixin, View):

    def post(self, request, pk):

        item = get_object_or_404(
            CartItem,
            id=pk,
            cart__user=request.user
        )


        item.delete()


        messages.success(
            request,
            "Товар удалён"
        )


        return redirect("cart")



class CartClearView(LoginRequiredMixin, View):

    def post(self, request):

        Cart.objects.filter(
            user=request.user
        ).delete()


        return redirect("cart")



# ==========================
# ЗАКАЗЫ
# ==========================


class CheckoutView(LoginRequiredMixin, View):

    def get(self, request):

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )


        return render(
            request,
            "orders/checkout.html",
            {
                "cart":cart
            }
        )


    def post(self, request):

        cart = Cart.objects.get(
            user=request.user
        )


        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                delivery_name=request.POST.get("delivery_name"),
                delivery_phone=request.POST.get("delivery_phone"),
                delivery_address=request.POST.get("delivery_address"),
                payment_method=request.POST.get("payment_method"),
                comment=request.POST.get("comment", ""),
                total_price=cart.total_price,
                delivery_price=cart.total_price * Decimal("0.03")
            )


            for item in cart.items.all():

                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    product_name=item.product.name,
                    product_price=item.product.price,
                    quantity=item.quantity
                )


                item.product.stock -= item.quantity
                item.product.save()


            cart.delete()



        return redirect(
            "order_detail",
            pk=order.id
        )




class OrderPageListView(LoginRequiredMixin, View):

    def get(self, request):

        orders = Order.objects.filter(
            user=request.user
        ).prefetch_related(
            "items"
        )


        return render(
            request,
            "orders/order_list_page.html",
            {
                "orders":orders
            }
        )



class OrderPageDetailView(LoginRequiredMixin, View):

    def get(self, request, pk):

        order = get_object_or_404(
            Order,
            id=pk,
            user=request.user
        )


        return render(
            request,
            "orders/order_detail.html",
            {
                "order":order
            }
        )



class OrderCancelView(LoginRequiredMixin, View):

    def post(self, request, pk):

        order = get_object_or_404(
            Order,
            id=pk,
            user=request.user
        )


        order.status = "cancelled"
        order.save()


        return redirect(
            "order_list"
        )