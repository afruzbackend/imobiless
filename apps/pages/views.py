from django.shortcuts import render

from apps.catalog.models import Product, Category, Brand


def home(request):
    active = Product.objects.filter(is_active=True).select_related('category', 'brand')
    ctx = {
        'featured': active.filter(is_featured=True)[:8] or active[:8],
        'bestsellers': active.filter(is_bestseller=True)[:8],
        'sale': active.filter(discount_price__isnull=False)[:8],
        'categories': Category.objects.filter(is_active=True)[:12],
        'brands': Brand.objects.all()[:12],
    }
    return render(request, 'pages/home.html', ctx)


def about(request):
    return render(request, 'pages/about.html')


def contact(request):
    return render(request, 'pages/contact.html')
