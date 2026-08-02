from django.db import models
from django.utils.text import slugify
from accounts.models import CustomUser


class Category(models.Model):
    name = models.CharField(max_length=100, db_index=True)
    slug = models.SlugField(max_length=120, unique=True, null=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='products_images/', null=True, blank=True)

    class Meta:
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        # Auto-slugify category name
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True, db_index=True)
    slug = models.SlugField(max_length=120, unique=True, null=True, blank=True)
    logo = models.ImageField(upload_to='brands_images/', null=True, blank=True)


    def save(self, *args, **kwargs):
        # Auto-generate slug if it doesn't exist yet
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, models.PROTECT, related_name='products')
    
    # Core Identification
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, null=True, blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name='products', default=None)
    sku = models.CharField(max_length=50, unique=True, null=True, blank=True)
    
    # Pricing & Stock
    buy_price = models.DecimalField(max_digits=10, decimal_places=2, default=350.00, help_text="Your cost to purchase the item.")
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="The price the customer pays.")
    has_discount = models.BooleanField(default=False)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    inventory = models.PositiveIntegerField(default=0)
    
    # Tech Specifications (Dynamic Data)
    specifications = models.JSONField(default=dict, blank=True)
    
    # Media & Store Visibility
    image = models.ImageField(upload_to='products_images/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    # Wishlist Relationship
    wishlist = models.ManyToManyField('Wishlist', related_name='wishlisted_products', blank=True, through='WishlistItem')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def get_effective_price(self):
        """Return discount_price if has_discount=True, else regular price."""
        if self.has_discount and self.discount_price:
            return self.discount_price
        return self.price


    def save(self, *args, **kwargs):
        # Auto-slugify product title
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} - ${self.price}"

    class Meta:
        ordering = ['-created_at']



class Wishlist(models.Model):
    """Main wishlist container for users."""
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='wishlist')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
 
    def __str__(self):
        return f"Wishlist for {self.user.username}"
 
    class Meta:
        ordering = ['-updated_at']
 
    def get_total_wishlist_value(self):
        """Calculate total value of all items in wishlist."""
        return sum(
            item.product.get_effective_price() * item.quantity 
            for item in self.items.all()
        )
 
    def get_item_count(self):
        """Get total number of items in wishlist."""
        return self.items.aggregate(
            total=models.Sum('quantity')
        )['total'] or 0
 
 
class WishlistItem(models.Model):
    """Individual items in a user's wishlist with quantity tracking."""
    wishlist = models.ForeignKey(Wishlist, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlist_items')
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)
 
    class Meta:
        unique_together = ('wishlist', 'product')
        ordering = ['-added_at']
 
    def __str__(self):
        return f"{self.product.title} in {self.wishlist.user.username}'s wishlist"
 
    def get_item_total(self):
        """Get total value for this wishlist item."""
        return self.product.get_effective_price() * self.quantity
 


