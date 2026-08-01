from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Category, Product, Brand
from .serializers import CategorySerializer, ProductSerializer, BrandSerializer
from accounts.permissions import IsManagerOrReadOnly
from rest_framework.pagination import PageNumberPagination
from django.views.generic import DetailView
from rest_framework.parsers import MultiPartParser, FormParser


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




