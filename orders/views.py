from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .permissions import IsManager
from .models import Cart, CartItem, Order
from .serializers import (
    CartSerializer,
    CartItemSerializer,
    OrderSerializer,
    OrderCreateSerializer,
    DashboardOrderSerializer,
)

class DashboardView(generics.ListAPIView):
    """
    GET /api/dashboard/ — all orders across all users, for Manager review.
    Deliberately NOT scoped to request.user, unlike every other order view —
    that's the entire point of this endpoint, and why it's Manager-gated.
    """
    serializer_class = DashboardOrderSerializer
    permission_classes = [IsManager]

    def get_queryset(self):
        return Order.objects.all().select_related("user").prefetch_related("items__item")

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            "count": queryset.count(),
            "orders": serializer.data,
        })

class CartDetailView(generics.RetrieveAPIView):
    """
    GET /cart/  — the authenticated user's cart, with items and running total.
    Cart is created lazily on first access rather than at user signup.
    """
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        cart, _ = Cart.objects.get_or_create(user=self.request.user)
        return cart


class CartItemListCreateView(generics.ListCreateAPIView):
    """
    GET  /cart/items/  — list items in the caller's cart.
    POST /cart/items/  — add an item (or bump quantity if already present).
    """
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            CartItem.objects
            .filter(cart__user=self.request.user)
            .select_related("item")
        )

    def perform_create(self, serializer):
        cart, _ = Cart.objects.get_or_create(user=self.request.user)
        serializer.save(cart=cart)


class CartItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET/PATCH/DELETE /cart/items/<id>/  — manage a single cart line.
    Scoped to the caller's own cart; another user's item is a 404, not a 403,
    to avoid leaking existence of other users' cart contents.
    """
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user)


class CartClearView(APIView):
    """
    DELETE /cart/clear/ — empty the caller's cart in one call.
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            cart.items.all().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class OrderListView(generics.ListAPIView):
    """
    GET /orders/ — the caller's own order history, newest first.
    Managers/staff should use a separate, explicitly-permissioned endpoint
    rather than this one branching on role — keeps the query surface honest.
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Order.objects
            .filter(user=self.request.user)
            .prefetch_related("items__item")
        )


class OrderDetailView(generics.RetrieveAPIView):
    """
    GET /orders/<id>/ — a single order belonging to the caller.
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items__item")


class CheckoutView(generics.CreateAPIView):
    """
    POST /orders/checkout/ — converts the caller's cart into an Order.
    Cart resolution, total calculation, and atomicity all live in
    OrderCreateSerializer; the view stays a thin HTTP boundary.
    """
    serializer_class = OrderCreateSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        # Re-serialize with the read-facing OrderSerializer so the response
        # includes nested items, not just the create-time fields.
        output = OrderSerializer(order, context=self.get_serializer_context())
        return Response(output.data, status=status.HTTP_201_CREATED)


    