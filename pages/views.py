from django.shortcuts import render
from django.shortcuts import render, get_object_or_404
from products.models import Product

def home_page(request):
    return render(request, 'home.html')


def products_page(request):
    return render(request, 'products.html')


def one_products_page(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'product_detail.html', {
        'product': product,
        'product_slug': product.slug,
    })

def order_confirmation_page(request):
    return render(request, 'order_confirmation.html')

def stock_manager_page(request):
    return render(request, 'stock_manager.html')

def categories_page(request):
    return render(request, 'categories.html')

def dashboard_page(request):
    return render(request, 'dashboard.html')


def members_page(request):
    return render(request, 'members.html')

def myorders_page(request):
    return render(request, 'my_orders.html')


def about_page(request):
    return render(request, 'about.html')



def myaccount_page(request):
    return render(request, 'my_account.html')


def signup_page(request):
    return render(request, 'signup.html')


def login_page(request): 
    return render(request, 'login.html')


def logout_page(request):
    return render(request, 'logout.html')






