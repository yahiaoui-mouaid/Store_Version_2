from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from products.views import CategoryViewSet, ProductViewSet, BrandViewSet, WishlistViewSet, WishlistItemViewSet

from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView


router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='products')
router.register(r'brands', BrandViewSet, basename='brands')
router.register(r'wishlists', WishlistViewSet, basename='wishlist')
router.register(r'wishlist-items', WishlistItemViewSet, basename='wishlist-item')




urlpatterns = [
    path('admin', admin.site.urls),
    # Note: in production i have to write 'path(ADMIN_URL, admin.site.urls)' + ADMIN_URL = os.environ.get('DJANGO_ADMIN_URL', 'admin/') 'outside of urlpatterns'
    # so any one who tries to access /admin/ he wont now the real 'random' name of that endpoint
    


    # Point the standard web pages to the new 'pages' app
    path('', include('pages.urls')),


    # Point the standard web pages to the new 'orders' app
    path("api/", include("orders.urls")),

    # Djoser authentication endpoints:
    path('api/auth/', include('djoser.urls')),
    path('api/auth/', include('djoser.urls.jwt')),


    # Centralized API router
    path('api/', include(router.urls)),

    # drf-spectacular endpoints
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)



