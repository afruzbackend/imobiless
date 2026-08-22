from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, get_object_or_404, render
from django.views.decorators.http import require_POST

from apps.catalog.models import Product


def cart_detail(request):
    return render(request, 'cart/cart.html')


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    try:
        qty = int(request.POST.get('qty', 1))
    except (TypeError, ValueError):
        qty = 1
    replace = request.POST.get('replace') == '1'
    request.cart.add(product, qty=qty, replace=replace)

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'count': len(request.cart), 'total': float(request.cart.total)})
    messages.success(request, f'"{product.title}" savatga qo\'shildi.')
    return redirect(request.META.get('HTTP_REFERER', 'catalog:product_list'))


@require_POST
def cart_remove(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    request.cart.remove(product)
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'count': len(request.cart), 'total': float(request.cart.total)})
    return redirect('cart:detail')


@require_POST
def cart_clear(request):
    request.cart.clear()
    return redirect('cart:detail')
