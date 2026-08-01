from django.urls import path
from . import views



app_name = 'pages'

urlpatterns = [
    path('', views.home_page, name='home'), 
    path('products/', views.products_page, name='products'),
    path('products/<slug:slug>/', views.one_products_page, name='product_detail'),

    path('order-confirmation/', views.order_confirmation_page, name='order-confirmation'),
    
    path('myaccount/', views.myaccount_page, name='myaccount'),
    path('categories/', views.categories_page, name='categories'),
    path('myorders/', views.myorders_page, name='myorders'),
    path('dashboard/', views.dashboard_page, name='dashboard'),
    path('stock/', views.stock_manager_page, name='stock_manager'),
    path('members/', views.members_page, name='members'),


    path('about/', views.about_page, name='about'),


    path('signup/', views.signup_page, name='signup'),
    path('login/', views.login_page, name='login'),
    path('logout/', views.logout_page, name='logout'),
]





