from django.shortcuts import render



def home_page(request):
    return render(request, 'home.html')


def products_page(request):
    return render(request, 'products.html')


def categories_page(request):
    return render(request, 'categories.html')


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






