from rest_framework import serializers
from .models import Category, Product, Brand


class CategorySerializer(serializers.ModelSerializer):
    # Calculates total items assigned to this category on the fly
    total_products = serializers.IntegerField(source='products.count', read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'total_products']
        read_only_fields = ['id', 'slug']


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ['id', 'name', 'slug', 'logo']
        read_only_fields = ['id', 'slug']


class ProductSerializer(serializers.ModelSerializer):
    category_detail = CategorySerializer(source='category', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)

    is_on_sale = serializers.SerializerMethodField()
    discount_percentage = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'category_detail', 'title', 'slug',
            'brand', 'brand_name', 'sku', 'price', 'buy_price',
            'has_discount', 'discount_price', 'is_on_sale',
            'discount_percentage', 'inventory', 'specifications',
            'image', 'is_active', 'is_featured', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']

    def _user_can_view_buy_price(self, user):
        return bool(
            user and user.is_authenticated and user.role == 'manager'
        )

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        if not self._user_can_view_buy_price(user):
            representation.pop('buy_price', None)
        return representation

    def get_is_on_sale(self, obj) -> bool:
        return obj.has_discount and obj.discount_price is not None and obj.discount_price < obj.price

    def get_discount_percentage(self, obj) -> int:
        if self.get_is_on_sale(obj):
            savings = obj.price - obj.discount_price
            return round((savings / obj.price) * 100)
        return 0

    def validate(self, attrs):
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        if 'buy_price' in self.initial_data and not self._user_can_view_buy_price(user):
            raise serializers.ValidationError({
                "buy_price": "You do not have permission to set this field."
            })

        has_discount = attrs.get('has_discount', getattr(self.instance, 'has_discount', False))
        price = attrs.get('price', getattr(self.instance, 'price', None))
        discount_price = attrs.get('discount_price', getattr(self.instance, 'discount_price', None))

        if has_discount:
            if discount_price is None:
                raise serializers.ValidationError({
                    "discount_price": "Enter a discount amount, or set has_discount to false."
                })
            if price and discount_price >= price:
                raise serializers.ValidationError({
                    "discount_price": "Discount price must be strictly lower than the regular price."
                })
        else:
            attrs['discount_price'] = None

        return attrs


