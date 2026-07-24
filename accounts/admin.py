from django.contrib import admin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('email', 'phone_number', 'is_verified', 'role', 'created_at', 'updated_at')  # Columns in list view
    list_filter = ('role', 'is_verified', 'created_at')             # Sidebar filters
    search_fields = ('email', 'phone_number')            # Search box
    ordering = ('-created_at',)                        # Default sort order
    readonly_fields = ('created_at', 'updated_at')     # Non-editable fields



