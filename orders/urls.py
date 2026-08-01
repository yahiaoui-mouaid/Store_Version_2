from django.urls import path

from .views import (
    CartDetailView,
    CartItemListCreateView,
    CartItemDetailView,
    CartClearView,
    OrderListView,
    OrderDetailView,
    CheckoutView,
    DashboardView,
)

app_name = "cart"

urlpatterns = [
    path("cart/", CartDetailView.as_view(), name="cart-detail"),
    path("cart/clear/", CartClearView.as_view(), name="cart-clear"),
    path("cart/items/", CartItemListCreateView.as_view(), name="cart-item-list"),
    path("cart/items/<int:pk>/", CartItemDetailView.as_view(), name="cart-item-detail"),
    path("dashboard/", DashboardView.as_view(), name="order-dashboard"),
    path("orders/", OrderListView.as_view(), name="order-list"),
    path("orders/checkout/", CheckoutView.as_view(), name="order-checkout"),
    path("orders/<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
]

