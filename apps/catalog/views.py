from django.core.paginator import Paginator
from django.db.models import Q, F
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404

from .models import Product, Category, Brand


def _filtered_products(request, base_qs):
    qs = base_qs
    q = request.GET.get('q', '').strip()
    brand = request.GET.get('brand', '').strip()
    cond = request.GET.get('condition', '').strip()
    pmin = request.GET.get('min', '').strip()
    pmax = request.GET.get('max', '').strip()
    installment = request.GET.get('installment', '').strip()
    sort = request.GET.get('sort', '').strip()

    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(description__icontains=q) |
            Q(brand__name__icontains=q) | Q(category__name__icontains=q) |
            Q(color__icontains=q)
        )
    if brand:
        qs = qs.filter(brand__slug=brand)
    if cond:
        qs = qs.filter(condition=cond)
    if installment == '1':
        qs = qs.filter(installment=True)
    if pmin.isdigit():
        qs = qs.filter(price__gte=int(pmin))
    if pmax.isdigit():
        qs = qs.filter(price__lte=int(pmax))

    if sort == 'price_asc':
        qs = qs.order_by('price')
    elif sort == 'price_desc':
        qs = qs.order_by('-price')
    elif sort == 'popular':
        qs = qs.order_by('-views')
    else:
        qs = qs.order_by('-created_at')
    return qs


def product_list(request):
    base = Product.objects.filter(is_active=True).select_related('category', 'brand')
    qs = _filtered_products(request, base)
    paginator = Paginator(qs, 12)
    page = paginator.get_page(request.GET.get('page'))
    ctx = {
        'page_obj': page,
        'products': page.object_list,
        'brands': Brand.objects.all(),
        'title': 'Barcha mahsulotlar',
        'total': paginator.count,
    }
    return render(request, 'catalog/product_list.html', ctx)


def category_view(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    base = Product.objects.filter(is_active=True, category=category).select_related('category', 'brand')
    qs = _filtered_products(request, base)
    paginator = Paginator(qs, 12)
    page = paginator.get_page(request.GET.get('page'))
    ctx = {
        'category': category,
        'page_obj': page,
        'products': page.object_list,
        'brands': Brand.objects.filter(products__category=category).distinct(),
        'title': category.name,
        'total': paginator.count,
    }
    return render(request, 'catalog/product_list.html', ctx)


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related('category', 'brand').prefetch_related('images'),
        slug=slug, is_active=True,
    )
    Product.objects.filter(pk=product.pk).update(views=F('views') + 1)
    related = (Product.objects.filter(is_active=True, category=product.category)
               .exclude(pk=product.pk).select_related('brand')[:4])
    return render(request, 'catalog/product_detail.html', {
        'product': product,
        'related': related,
    })


def search(request):
    return product_list(request)


def search_suggest(request):
    """JSON autocomplete for the smart search bar."""
    q = request.GET.get('q', '').strip()[:100]  # Query uzunligini cheklash
    results = []
    if 1 <= len(q) <= 100:
        qs = (Product.objects.filter(is_active=True)
              .filter(Q(title__icontains=q) | Q(brand__name__icontains=q) |
                      Q(category__name__icontains=q))
              .select_related('category', 'brand')
              .prefetch_related('images')[:8])
        for p in qs:
            results.append({
                'title': p.title,
                'category': p.category.name,
                'price': float(p.final_price),
                'image': p.display_image,
                'url': p.get_absolute_url(),
            })
    return JsonResponse({'results': results})
