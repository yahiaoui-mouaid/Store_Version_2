from django.contrib import admin
from .models import Category, Product, Brand


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'description', 'image']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'logo']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'category',
        'brand',
        'price',
        'buy_price',
        'discount_price',
        'inventory',
        'is_active',
        'is_featured',
        'updated_at',
    ]
    list_filter = ['category', 'brand', 'is_active', 'is_featured', 'created_at']
    list_editable = ['price', 'discount_price', 'inventory', 'is_active', 'is_featured']
    search_fields = ['title', 'sku', 'brand', 'category__name']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']


    