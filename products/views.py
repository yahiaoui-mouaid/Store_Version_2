from rest_framework import viewsets, filters
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from .models import Category, Product, Brand, Wishlist, WishlistItem, Product
from .serializers import (
    WishlistSerializer,
    WishlistDetailSerializer,
    WishlistItemSerializer,
    AddToWishlistSerializer,
    RemoveFromWishlistSerializer, 
    CategorySerializer, 
    ProductSerializer, 
    BrandSerializer
)

from accounts.permissions import IsManagerOrReadOnly
from rest_framework.pagination import PageNumberPagination
from django.views.generic import DetailView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

class TenPerPagePagination(PageNumberPagination):
    page_size = 10


class CategoryViewSet(viewsets.ModelViewSet):
    """
    Read-only viewset for browsing categories.
    """
    permission_classes = [IsManagerOrReadOnly]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    pagination_class = TenPerPagePagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name']


class BrandViewSet(viewsets.ModelViewSet):
    """
    ViewSet for viewing, searching, and managing brands.
    """
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer
    permission_classes = [IsManagerOrReadOnly]
    pagination_class = TenPerPagePagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name']
    parser_classes = [MultiPartParser, FormParser]


class ProductViewSet(viewsets.ModelViewSet):
    """
    Full CRUD viewset for products with search, category filtering, and sorting.
    """
    permission_classes = [IsManagerOrReadOnly]

    # select_related joins category table instantly to eliminate N+1 database queries
    queryset = Product.objects.select_related('category').all()
    serializer_class = ProductSerializer
    
    # Enable filtering engines
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
        
    ]

    # Exact field filters: ?category=1 or ?brand=Apple
    filterset_fields = {
        'category': ['exact'],
        'category__slug': ['exact'],
        'brand': ['exact'],
        'is_featured': ['exact'],
        'price': ['gte', 'lte'],  # Enables min/max price range filtering
        'is_active': ['exact'],
        'has_discount': ['exact'],

    }

    # Full-text search: ?search=macbook
    search_fields = ['title', 'sku', 'category__name', 'brand__name']

    # Sorting options: ?ordering=-price or ?ordering=title
    ordering_fields = ['price', 'created_at', 'title']
    ordering = ['-created_at']  # Default sorting
    lookup_field = 'slug'


class ProductDetailView(DetailView):
    model = Product
    context_object_name = 'product' # Allows you to use {{ product }} in the template
    
    # Override this to look up by slug instead of the default ID
    def get_object(self, queryset=None):
        return Product.objects.select_related('category').get(slug=self.kwargs['slug'])


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow users to edit their own wishlist.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return request.user == obj.user or request.user.is_staff
        # Write permissions are only allowed to the owner of the wishlist
        return obj.user == request.user





class WishlistViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user wishlists.
    
    Endpoints:
    - GET /wishlists/ - List all user wishlists (admin only, or own wishlist)
    - GET /wishlists/{id}/ - Retrieve specific wishlist
    - GET /wishlists/me/ - Get current user's wishlist
    - POST /wishlists/{id}/add-item/ - Add item to wishlist
    - POST /wishlists/{id}/remove-item/ - Remove item from wishlist
    - PATCH /wishlists/{id}/items/{item_id}/ - Update wishlist item
    - DELETE /wishlists/{id}/items/{item_id}/ - Delete wishlist item
    - POST /wishlists/{id}/clear/ - Clear entire wishlist
    """
    
    serializer_class = WishlistSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    lookup_field = 'id'
    
    def get_queryset(self):
        """Return wishlists based on user permissions."""
        user = self.request.user
        if user.is_staff:
            return Wishlist.objects.all()
        return Wishlist.objects.filter(user=user)
    
    def get_serializer_class(self):
        """Use detailed serializer for retrieve action."""
        if self.action == 'retrieve':
            return WishlistDetailSerializer
        return WishlistSerializer
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        """Get or create current user's wishlist."""
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        serializer = self.get_serializer(wishlist)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], url_path='add_item')
    def add_item(self, request, id=None):
        """Add an item to the wishlist."""
        wishlist = self.get_object()
        
        # Verify user owns this wishlist
        if wishlist.user != request.user and not request.user.is_staff:
            return Response(
                {'detail': 'You do not have permission to modify this wishlist.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = AddToWishlistSerializer(data=request.data)
        if serializer.is_valid():
            product = get_object_or_404(Product, id=serializer.validated_data['product_id'])
            quantity = serializer.validated_data.get('quantity', 1)
            
            # Add or update wishlist item
            wishlist_item, created = WishlistItem.objects.update_or_create(
                wishlist=wishlist,
                product=product,
                defaults={
                    'quantity': quantity,
                }
            )
            
            item_serializer = WishlistItemSerializer(wishlist_item)
            message = 'Item added to wishlist.' if created else 'Wishlist item updated.'
            
            return Response(
                {
                    'detail': message,
                    'item': item_serializer.data
                },
                status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], url_path='remove_item')
    def remove_item(self, request, id=None):
        """Remove an item from the wishlist."""
        wishlist = self.get_object()
        
        # Verify user owns this wishlist
        if wishlist.user != request.user and not request.user.is_staff:
            return Response(
                {'detail': 'You do not have permission to modify this wishlist.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = RemoveFromWishlistSerializer(data=request.data)
        if serializer.is_valid():
            product_id = serializer.validated_data['product_id']
            
            try:
                wishlist_item = WishlistItem.objects.get(
                    wishlist=wishlist,
                    product_id=product_id
                )
                wishlist_item.delete()
                return Response(
                    {'detail': 'Item removed from wishlist.'},
                    status=status.HTTP_204_NO_CONTENT
                )
            except WishlistItem.DoesNotExist:
                return Response(
                    {'detail': 'Item not found in wishlist.'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['patch'])
    def update_item(self, request, id=None):
        """Update a wishlist item's quantity and notes."""
        wishlist = self.get_object()
        
        # Verify user owns this wishlist
        if wishlist.user != request.user and not request.user.is_staff:
            return Response(
                {'detail': 'You do not have permission to modify this wishlist.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        product_id = request.data.get('product_id')
        if not product_id:
            return Response(
                {'detail': 'product_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            wishlist_item = WishlistItem.objects.get(
                wishlist=wishlist,
                product_id=product_id
            )
            
            serializer = WishlistItemSerializer(wishlist_item, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        except WishlistItem.DoesNotExist:
            return Response(
                {'detail': 'Item not found in wishlist.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'])
    def clear(self, request, id=None):
        """Clear entire wishlist."""
        wishlist = self.get_object()
        
        # Verify user owns this wishlist
        if wishlist.user != request.user and not request.user.is_staff:
            return Response(
                {'detail': 'You do not have permission to modify this wishlist.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        item_count = wishlist.items.count()
        wishlist.items.all().delete()
        
        return Response(
            {'detail': f'{item_count} items removed from wishlist.'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['get'])
    def check_product(self, request, id=None):
        """Check if a product is in the wishlist."""
        wishlist = self.get_object()
        product_id = request.query_params.get('product_id')
        
        if not product_id:
            return Response(
                {'detail': 'product_id query parameter is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            wishlist_item = WishlistItem.objects.get(
                wishlist=wishlist,
                product_id=product_id
            )
            serializer = WishlistItemSerializer(wishlist_item)
            return Response(
                {
                    'in_wishlist': True,
                    'item': serializer.data
                },
                status=status.HTTP_200_OK
            )
        except WishlistItem.DoesNotExist:
            return Response(
                {'in_wishlist': False},
                status=status.HTTP_200_OK
            )




class WishlistItemViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing individual wishlist items.
    
    Endpoints:
    - GET /wishlist-items/ - List all items (filtered by user's wishlists)
    - GET /wishlist-items/{id}/ - Retrieve specific item
    - PATCH /wishlist-items/{id}/ - Update item (quantity, notes)
    - DELETE /wishlist-items/{id}/ - Delete item
    """
    
    serializer_class = WishlistItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Return only items from user's wishlist."""
        user = self.request.user
        if user.is_staff:
            return WishlistItem.objects.all()
        return WishlistItem.objects.filter(wishlist__user=user)
    
    def perform_destroy(self, instance):
        """Override destroy to check permissions."""
        if instance.wishlist.user != self.request.user and not self.request.user.is_staff:
            self.permission_denied(self.request)
        super().perform_destroy(instance)
    
    def perform_update(self, serializer):
        """Override update to check permissions."""
        instance = self.get_object()
        if instance.wishlist.user != self.request.user and not self.request.user.is_staff:
            self.permission_denied(self.request)
        super().perform_update(serializer)











