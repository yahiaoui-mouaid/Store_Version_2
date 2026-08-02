from django.contrib import admin
from .models import Category, Product, Brand, Category, Brand, Product, Wishlist, WishlistItem
from django.utils.html import format_html
from django.urls import reverse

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




class WishlistItemInline(admin.TabularInline):
    """Inline admin for WishlistItem within Wishlist."""
    model = WishlistItem
    extra = 0
    readonly_fields = ('product_link', 'added_at', 'item_total')
    fields = ('product', 'product_link', 'quantity', 'notes', 'added_at', 'item_total')
    
    def product_link(self, obj):
        if obj.product:
            url = reverse('admin:app_product_change', args=[obj.product.id])
            return format_html('<a href="{}">{}</a>', url, obj.product.title)
        return '-'
    product_link.short_description = 'Product Link'
    
    def item_total(self, obj):
        return format_html(
            '<span style="color: green; font-weight: bold;">${}</span>',
            obj.get_item_total()
        )
    item_total.short_description = 'Item Total'
    
    def has_add_permission(self, request, obj=None):
        # Prevent adding items directly from inline
        return False
 
 
@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'item_count_display',
        'total_value_display',
        'updated_at',
        'manage_items'
    )
    list_filter = ('created_at', 'updated_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('user', 'created_at', 'updated_at', 'stats_display')
    inlines = [WishlistItemInline]
    
    fieldsets = (
        ('User & Basic Info', {
            'fields': ('user', 'created_at', 'updated_at')
        }),
        ('Wishlist Statistics', {
            'fields': ('stats_display',),
            'classes': ('wide',)
        })
    )
    
    def get_queryset(self, request):
        """Optimize queryset with prefetch_related."""
        queryset = super().get_queryset(request)
        return queryset.prefetch_related('items__product')
    
    def item_count_display(self, obj):
        count = obj.get_item_count()
        return format_html(
            '<span style="background-color: #e8f4f8; padding: 3px 8px; border-radius: 3px;">{} item{}</span>',
            count,
            's' if count != 1 else ''
        )
    item_count_display.short_description = 'Items'
    
    def total_value_display(self, obj):
        total = obj.get_total_wishlist_value()
        return format_html(
            '<span style="color: green; font-weight: bold;">${:.2f}</span>',
            total
        )
    total_value_display.short_description = 'Total Value'
    
    def stats_display(self, obj):
        items = obj.items.all()
        total_items = sum(item.quantity for item in items)
        total_value = obj.get_total_wishlist_value()
        
        stats_html = f"""
        <div style="background-color: #f5f5f5; padding: 15px; border-radius: 5px;">
            <table style="width: 100%;">
                <tr>
                    <td style="font-weight: bold;">Total Items:</td>
                    <td>{total_items}</td>
                </tr>
                <tr>
                    <td style="font-weight: bold;">Unique Products:</td>
                    <td>{items.count()}</td>
                </tr>
                <tr>
                    <td style="font-weight: bold;">Total Value:</td>
                    <td style="color: green;">${total_value:.2f}</td>
                </tr>
            </table>
        </div>
        """
        return format_html(stats_html)
    stats_display.short_description = 'Wishlist Statistics'
    
    def manage_items(self, obj):
        url = reverse('admin:app_wishlist_change', args=[obj.id])
        return format_html('<a class="button" href="{}">Manage Items</a>', url)
    manage_items.short_description = 'Actions'
    
    def has_add_permission(self, request):
        # Wishlists are auto-created via signals, prevent manual creation
        return False
 
 
@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = (
        'product_link',
        'user_link',
        'quantity',
        'item_total',
        'added_at'
    )
    list_filter = ('added_at', 'wishlist__user')
    search_fields = (
        'product__title',
        'wishlist__user__username',
        'wishlist__user__email'
    )
    readonly_fields = ('added_at', 'product_link', 'user_link', 'item_total')
    
    fieldsets = (
        ('Item Info', {
            'fields': ('wishlist', 'product', 'product_link', 'quantity', 'notes')
        }),
        ('User & Metadata', {
            'fields': ('user_link', 'added_at', 'item_total'),
            'classes': ('collapse',)
        })
    )
    
    def get_queryset(self, request):
        """Optimize queryset."""
        queryset = super().get_queryset(request)
        return queryset.select_related('product', 'wishlist__user')
    
    def product_link(self, obj):
        url = reverse('admin:app_product_change', args=[obj.product.id])
        return format_html('<a href="{}">{}</a>', url, obj.product.title)
    product_link.short_description = 'Product'
    
    def user_link(self, obj):
        url = reverse('admin:auth_user_change', args=[obj.wishlist.user.id])
        return format_html('<a href="{}">{}</a>', url, obj.wishlist.user.username)
    user_link.short_description = 'User'
    
    def item_total(self, obj):
        return format_html(
            '<span style="color: green; font-weight: bold;">${:.2f}</span>',
            obj.get_item_total()
        )
    item_total.short_description = 'Total'
 

    