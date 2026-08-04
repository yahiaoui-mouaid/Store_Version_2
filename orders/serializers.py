from rest_framework import serializers
from products.models import Product
from products.serializers import ProductSerializer
from .models import Cart, CartItem, Order, OrderItem




class OrderItemSerializer(serializers.ModelSerializer):
    item = ProductSerializer(read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ["id", "item", "quantity", "price_at_time", "subtotal"]
        read_only_fields = fields  # order items are immutable once placed

    def get_subtotal(self, obj):
        return obj.quantity * obj.price_at_time



class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Order
        fields = ["id", "user", "status", "total_price", "date_ordered", "items"]
        read_only_fields = ["user", "total_price", "date_ordered"]



class OrderCreateSerializer(serializers.ModelSerializer):
    """
    Checkout serializer: builds an Order + OrderItems from the caller's Cart.
    The cart is resolved from request.user in the view, not from client input.
    """

    class Meta:
        model = Order
        fields = ["id", "status", "total_price", "date_ordered"]
        read_only_fields = ["id", "total_price", "date_ordered"]

    def validate(self, attrs):
        request = self.context["request"]
        cart = getattr(request.user, "cart", None)
        if not cart or not cart.items.exists():
            raise serializers.ValidationError("Cart is empty — nothing to order.")
        attrs["_cart"] = cart
        return attrs

    def create(self, validated_data):
        from django.db import transaction

        cart = validated_data.pop("_cart")
        request = self.context["request"]

        # The 'atomic' block guarantees all of this succeeds, or NONE of it saves.
        with transaction.atomic():
            cart_items = list(cart.items.select_related("item"))

            # 1. Check stock and deduct inventory BEFORE creating the order
            for ci in cart_items:
                product = ci.item
                
                if product.inventory < ci.quantity:
                    # If out of stock, this breaks the transaction and sends a 400 error
                    raise serializers.ValidationError(
                        {"error": f"Your requested quantity for {product.title} is bigger than what we have in stock. We have only {product.inventory} left!"}
                    )
                
                # 2. Subtract the stock and save the product
                product.inventory -= ci.quantity
                product.save()

            # 3. Calculate total and create the final order
            total = sum(ci.quantity * ci.item.get_effective_price() for ci in cart_items)

            order = Order.objects.create(user=request.user, total_price=total)
            
            OrderItem.objects.bulk_create([
                OrderItem(
                    order=order,
                    item=ci.item,
                    quantity=ci.quantity,
                    price_at_time=ci.item.get_effective_price(),
                )
                for ci in cart_items
            ])
            
            # 4. Empty the cart
            cart.items.all().delete()

        return order



class CartItemSerializer(serializers.ModelSerializer):
    """
    Read: full menu item detail nested.
    Write: client sends `item_id` + `quantity`.
    """
    item = ProductSerializer(read_only=True)
    item_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source="item", write_only=True
    )
    unit_price = serializers.SerializerMethodField()
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ["id", "item", "item_id", "quantity", "unit_price", "subtotal"]


    def get_unit_price(self, obj):
        return obj.item.get_effective_price()

    def get_subtotal(self, obj):
        return obj.quantity * obj.item.get_effective_price()

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError("Quantity must be at least 1.")
        return value

    def create(self, validated_data):
        # Cart is injected by the view via save(cart=...); avoid duplicate rows
        # for the same item by bumping quantity instead of erroring on the
        # unique_together constraint.
        cart = validated_data["cart"]
        item = validated_data["item"]
        quantity = validated_data.get("quantity", 1)

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart, item=item, defaults={"quantity": quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save(update_fields=["quantity"])
        return cart_item


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ["id", "user", "items", "total_price"]
        read_only_fields = ["user"]


    def get_total_price(self, obj):
        return sum(
            ci.quantity * ci.item.get_effective_price()
            for ci in obj.items.select_related("item")
        )




class DashboardOrderSerializer(serializers.ModelSerializer):
    """
    Manager-facing order serializer. Unlike OrderSerializer, this exposes
    who placed the order and their role — needed for the dashboard's
    role badges, since that can't be reliably derived from str(user).
    """
    items = OrderItemSerializer(many=True, read_only=True)
    user_display = serializers.SerializerMethodField()
    user_role = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "id", "status", "total_price", "date_ordered",
            "items", "user_display", "user_role",
        ]

    def get_user_display(self, obj):
        # Adjust to whatever your CustomUser considers a display name
        # (e.g. full name, username) — falls back to email.
        return getattr(obj.user, "get_full_name", lambda: "")() or obj.user.email

    def get_user_role(self, obj):
        # Adjust field name to match CustomUser's actual role attribute.
        return getattr(obj.user, "role", None)


