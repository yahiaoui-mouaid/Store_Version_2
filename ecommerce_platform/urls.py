from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter


router = DefaultRouter()


urlpatterns = [
    path('admin', admin.site.urls),
    # Note: in production i have to write 'path(ADMIN_URL, admin.site.urls)' + ADMIN_URL = os.environ.get('DJANGO_ADMIN_URL', 'admin/') 'outside of urlpatterns'
    # so any one who tries to access /admin/ he wont now the real 'random' name of that endpoint
    


    # Point the standard web pages to the new 'pages' app
    path('', include('pages.urls')),

    # Djoser authentication endpoints:
    path('api/auth/', include('djoser.urls')),
    path('api/auth/', include('djoser.urls.jwt')),


    # Centralized API router
    path('api/', include(router.urls)),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)



