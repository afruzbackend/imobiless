from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from apps.catalog.models import Product
from .forms import CheckoutForm, NasiyaForm
from .models import Order, OrderItem, NasiyaApplication, WishlistItem, Coupon, PaymentCard


@login_required
def checkout(request):
    cart = request.cart
    if len(cart) == 0:
        messages.info(request, 'Savat bo\'sh.')
        return redirect('catalog:product_list')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total = cart.total
            order.save()
            for row in cart:
                OrderItem.objects.create(
                    order=order, product=row['product'], title=row['product'].title,
                    price=row['price'], qty=row['qty'],
                )
            return redirect('orders:pay', order_id=order.id)
    else:
        initial = {'full_name': request.user.get_full_name() or request.user.username,
                   'phone': getattr(request.user, 'phone', '')}
        form = CheckoutForm(initial=initial)
    return render(request, 'orders/checkout.html', {'form': form})


@login_required
def pay(request, order_id):
    """Demo/mock payment page. No real money is moved."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.is_paid:
        return redirect('orders:success', order_id=order.id)

    if request.method == 'POST':
        # DEMO: mark as paid without contacting a real provider
        order.is_paid = True
        order.status = 'paid'
        order.demo_payment = True
        order.payment_method = request.POST.get('payment_method', order.payment_method)
        order.save()
        request.cart.clear()
        messages.success(request, 'To\'lov muvaffaqiyatli (demo rejim).')
        return redirect('orders:success', order_id=order.id)

    cards = PaymentCard.objects.filter(is_active=True)
    return render(request, 'orders/pay.html', {'order': order, 'cards': cards})


@login_required
def success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/success.html', {'order': order})


@login_required
def order_list(request):
    orders = request.user.orders.prefetch_related('items')
    nasiya = request.user.nasiya_apps.select_related('product')
    return render(request, 'orders/order_list.html', {'orders': orders, 'nasiya': nasiya})


# ═══════════════ Wishlist ═══════════════

@login_required
def wishlist_view(request):
    items = WishlistItem.objects.filter(user=request.user).select_related('product', 'product__category', 'product__brand')
    return render(request, 'orders/wishlist.html', {'items': items})


@login_required
@require_POST
def wishlist_toggle(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    item, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
    if not created:
        item.delete()
        state = 'removed'
    else:
        state = 'added'
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        count = WishlistItem.objects.filter(user=request.user).count()
        return JsonResponse({'state': state, 'count': count})
    messages.success(request, "Sevimlilardan olindi." if state == 'removed' else "Sevimlilarga qo'shildi.")
    return redirect(request.META.get('HTTP_REFERER', '/'))


# ═══════════════ Compare (session) ═══════════════

COMPARE_KEY = 'compare_ids'
COMPARE_MAX = 3


def _compare_ids(request):
    return request.session.get(COMPARE_KEY, [])


def compare_view(request):
    import re
    ids = _compare_ids(request)
    products = list(Product.objects.filter(id__in=ids, is_active=True).select_related('category', 'brand'))
    products.sort(key=lambda p: ids.index(p.id) if p.id in ids else 0)
    available_qs = Product.objects.filter(is_active=True).exclude(id__in=ids).select_related('category')
    if products:
        available_qs = available_qs.filter(category=products[0].category)
    available = list(available_qs.order_by('title')[:50])
    empty_slots = max(0, COMPARE_MAX - len(products))

    # ── Winner detection: for each metric, find the best product id ──
    def num(v):
        if v is None: return None
        m = re.search(r'\d+(?:\.\d+)?', str(v))
        return float(m.group()) if m else None

    winners = {}  # metric key → set of winning product ids
    if len(products) >= 2:
        def pick(key, values, mode='max'):
            # values: list of (product_id, numeric_value or None)
            vals = [(pid, v) for pid, v in values if v is not None]
            if not vals: return
            best = max(vals, key=lambda x: x[1])[1] if mode == 'max' else min(vals, key=lambda x: x[1])[1]
            winners[key] = {pid for pid, v in vals if v == best}

        pick('price',   [(p.id, float(p.final_price)) for p in products], 'min')
        pick('battery', [(p.id, num(p.attributes.get('battery'))) for p in products], 'max')
        pick('storage', [(p.id, num(p.attributes.get('storage'))) for p in products], 'max')
        pick('ram',     [(p.id, num(p.attributes.get('ram') or p.attributes.get('chip'))) for p in products], 'max')
        pick('screen',  [(p.id, num(p.attributes.get('screen'))) for p in products], 'max')
        pick('discount', [(p.id, p.discount_percent) for p in products], 'max')

    return render(request, 'orders/compare.html', {
        'products': products,
        'available': available,
        'empty_slots': range(empty_slots),
        'winners': winners,
    })


def compare_add(request, product_id):
    ids = _compare_ids(request)
    new_product = Product.objects.filter(id=product_id, is_active=True).select_related('category').first()
    if not new_product:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'ok': False, 'error': "Mahsulot topilmadi"})
        return redirect('orders:compare')

    if product_id not in ids:
        # Faqat bir xil kategoriya solishtiriladi
        if ids:
            first = Product.objects.filter(id=ids[0], is_active=True).select_related('category').first()
            if first and first.category_id != new_product.category_id:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'ok': False,
                        'error': f"Faqat bir xil turdagi mahsulotlarni solishtirsa bo'ladi. Hozir: {first.category.name}",
                        'current_category': first.category.name,
                    })
                return redirect('orders:compare')
        if len(ids) >= COMPARE_MAX:
            ids.pop(0)
        ids.append(product_id)
        request.session[COMPARE_KEY] = ids
        request.session.modified = True
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'ok': True, 'count': len(ids), 'ids': ids})
    return redirect('orders:compare')


def compare_remove(request, product_id):
    ids = [i for i in _compare_ids(request) if i != product_id]
    request.session[COMPARE_KEY] = ids
    request.session.modified = True
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'count': len(ids), 'ids': ids})
    return redirect('orders:compare')


# ═══════════════ Coupon ═══════════════

@require_POST
def coupon_apply(request):
    code = (request.POST.get('code') or '').strip().upper()
    coupon = Coupon.objects.filter(code__iexact=code).first()
    if coupon and coupon.is_valid():
        request.session['coupon_code'] = coupon.code
        request.session['coupon_percent'] = coupon.percent
        request.session.modified = True
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'ok': True, 'percent': coupon.percent, 'code': coupon.code})
        messages.success(request, f"Kupon qo'llandi: -{coupon.percent}%")
    else:
        request.session.pop('coupon_code', None)
        request.session.pop('coupon_percent', None)
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'ok': False, 'error': "Kupon topilmadi yoki amal muddati tugagan"})
        messages.error(request, "Kupon topilmadi yoki amal muddati tugagan")
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def nasiya_apply(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    if request.method == 'POST':
        form = NasiyaForm(request.POST)
        if form.is_valid():
            app = form.save(commit=False)
            app.user = request.user
            app.product = product
            app.save()
            messages.success(request, 'Nasiya arizangiz qabul qilindi. Tez orada bog\'lanamiz.')
            return redirect('orders:list')
    else:
        form = NasiyaForm(initial={'full_name': request.user.get_full_name() or request.user.username})
    return render(request, 'orders/nasiya.html', {'form': form, 'product': product})
