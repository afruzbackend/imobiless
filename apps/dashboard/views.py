from datetime import timedelta
from io import BytesIO

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Q
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.catalog.models import Product, Category, Brand, ProductImage
from apps.orders.models import Order, OrderItem, NasiyaApplication
from .decorators import staff_required
from .forms import (
    ProductForm, ProductImageFormSet,
    CategoryForm, BrandForm,
    OrderStatusForm, NasiyaStatusForm,
)

User = get_user_model()


# ───────────────── Dashboard ─────────────────

@staff_required
def index(request):
    today = timezone.now().date()
    month_start = today.replace(day=1)

    orders_qs = Order.objects.all()
    ctx = {
        'total_products': Product.objects.filter(is_active=True).count(),
        'total_orders': orders_qs.count(),
        'total_users': User.objects.count(),
        'total_revenue': orders_qs.filter(is_paid=True).aggregate(s=Sum('total'))['s'] or 0,

        'today_orders': orders_qs.filter(created_at__date=today).count(),
        'today_revenue': orders_qs.filter(is_paid=True, created_at__date=today).aggregate(s=Sum('total'))['s'] or 0,
        'month_orders': orders_qs.filter(created_at__date__gte=month_start).count(),
        'month_revenue': orders_qs.filter(is_paid=True, created_at__date__gte=month_start).aggregate(s=Sum('total'))['s'] or 0,

        'new_orders': orders_qs.filter(status='new').count(),
        'nasiya_new': NasiyaApplication.objects.filter(status='new').count(),

        'recent_orders': orders_qs.select_related('user')[:10],
        'top_products': Product.objects.filter(is_active=True).order_by('-views')[:5],
        'low_stock': Product.objects.filter(is_active=True, in_stock=False)[:5],
    }
    return render(request, 'dashboard/index.html', ctx)


# ───────────────── Mahsulotlar ─────────────────

@staff_required
def product_list(request):
    qs = Product.objects.select_related('category', 'brand').order_by('-created_at')
    q = request.GET.get('q', '').strip()
    cat = request.GET.get('cat', '')
    stock = request.GET.get('stock', '')

    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(brand__name__icontains=q))
    if cat:
        qs = qs.filter(category__slug=cat)
    if stock == '1':
        qs = qs.filter(in_stock=True)
    elif stock == '0':
        qs = qs.filter(in_stock=False)

    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get('page'))
    ctx = {
        'page_obj': page,
        'categories': Category.objects.filter(is_active=True),
        'search': q,
    }
    return render(request, 'dashboard/product_list.html', ctx)


@staff_required
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        formset = ProductImageFormSet(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            formset.instance = product
            if formset.is_valid():
                formset.save()
            messages.success(request, f'"{product.title}" qo\'shildi.')
            return redirect('dashboard:product_edit', pk=product.pk)
    else:
        form = ProductForm()
        formset = ProductImageFormSet()
    return render(request, 'dashboard/product_form.html', {
        'form': form, 'formset': formset, 'creating': True,
    })


@staff_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        formset = ProductImageFormSet(request.POST, request.FILES, instance=product)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, 'Saqlandi.')
            return redirect('dashboard:product_edit', pk=product.pk)
    else:
        form = ProductForm(instance=product)
        formset = ProductImageFormSet(instance=product)
    return render(request, 'dashboard/product_form.html', {
        'form': form, 'formset': formset, 'product': product, 'creating': False,
    })


@staff_required
@require_POST
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    title = product.title
    product.is_active = False
    product.save(update_fields=['is_active'])
    messages.success(request, f'"{title}" o\'chirildi (nofaol qilindi).')
    return redirect('dashboard:products')


# ───────────────── Kategoriyalar ─────────────────

@staff_required
def category_list(request):
    cats = Category.objects.annotate(prod_count=Count('products'))
    return render(request, 'dashboard/category_list.html', {'categories': cats})


@staff_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Kategoriya qo\'shildi.')
            return redirect('dashboard:categories')
    else:
        form = CategoryForm()
    return render(request, 'dashboard/category_form.html', {'form': form, 'creating': True})


@staff_required
def category_edit(request, pk):
    cat = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=cat)
        if form.is_valid():
            form.save()
            messages.success(request, 'Saqlandi.')
            return redirect('dashboard:categories')
    else:
        form = CategoryForm(instance=cat)
    return render(request, 'dashboard/category_form.html', {'form': form, 'category': cat, 'creating': False})


# ───────────────── Brendlar ─────────────────

@staff_required
def brand_list(request):
    brands = Brand.objects.annotate(prod_count=Count('products'))
    return render(request, 'dashboard/brand_list.html', {'brands': brands})


@staff_required
def brand_create(request):
    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Brend qo\'shildi.')
            return redirect('dashboard:brands')
    else:
        form = BrandForm()
    return render(request, 'dashboard/brand_form.html', {'form': form, 'creating': True})


@staff_required
def brand_edit(request, pk):
    brand = get_object_or_404(Brand, pk=pk)
    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES, instance=brand)
        if form.is_valid():
            form.save()
            messages.success(request, 'Saqlandi.')
            return redirect('dashboard:brands')
    else:
        form = BrandForm(instance=brand)
    return render(request, 'dashboard/brand_form.html', {'form': form, 'brand': brand, 'creating': False})


# ───────────────── Buyurtmalar ─────────────────

@staff_required
def order_list(request):
    qs = Order.objects.select_related('user').prefetch_related('items').order_by('-created_at')
    status = request.GET.get('status', '')
    q = request.GET.get('q', '').strip()
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(Q(full_name__icontains=q) | Q(phone__icontains=q) | Q(id__icontains=q))

    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'dashboard/order_list.html', {'page_obj': page, 'search': q, 'cur_status': status})


@staff_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related('items__product'), pk=pk)
    if request.method == 'POST':
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, f'Buyurtma #{order.pk} holati yangilandi.')
            return redirect('dashboard:order_detail', pk=order.pk)
    else:
        form = OrderStatusForm(instance=order)
    return render(request, 'dashboard/order_detail.html', {'order': order, 'form': form})


# ───────────────── Nasiya arizalari ─────────────────

@staff_required
def nasiya_list(request):
    qs = NasiyaApplication.objects.select_related('user', 'product').order_by('-created_at')
    status = request.GET.get('status', '')
    if status:
        qs = qs.filter(status=status)
    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'dashboard/nasiya_list.html', {'page_obj': page, 'cur_status': status})


@staff_required
@require_POST
def nasiya_update(request, pk):
    app = get_object_or_404(NasiyaApplication, pk=pk)
    form = NasiyaStatusForm(request.POST, instance=app)
    if form.is_valid():
        form.save()
        messages.success(request, f'Nasiya #{app.pk} holati yangilandi.')
    return redirect('dashboard:nasiya')


# ───────────────── Foydalanuvchilar ─────────────────

@staff_required
def user_list(request):
    qs = User.objects.order_by('-date_joined')
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(username__icontains=q) | Q(email__icontains=q) | Q(phone__icontains=q))
    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'dashboard/user_list.html', {'page_obj': page, 'search': q})


# ───────────────── Excel export ─────────────────

@staff_required
def export_products(request):
    from openpyxl import Workbook
    wb = Workbook(); ws = wb.active; ws.title = 'Mahsulotlar'
    ws.append(['ID', 'Nomi', 'Kategoriya', 'Brend', 'Narxi', 'Chegirma', 'Sotuvda', 'Faol', 'Ko\'rishlar'])
    for p in Product.objects.select_related('category', 'brand').all():
        ws.append([p.id, p.title, p.category.name, (p.brand.name if p.brand else ''),
                   int(p.price), (int(p.discount_price) if p.discount_price else ''),
                   'Ha' if p.in_stock else 'Yo\'q', 'Ha' if p.is_active else 'Yo\'q', p.views])
    buf = BytesIO(); wb.save(buf); buf.seek(0)
    resp = HttpResponse(buf.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    resp['Content-Disposition'] = 'attachment; filename="mahsulotlar.xlsx"'
    return resp


@staff_required
def export_orders(request):
    from openpyxl import Workbook
    wb = Workbook(); ws = wb.active; ws.title = 'Buyurtmalar'
    ws.append(['ID', 'Mijoz', 'Telefon', 'Manzil', 'Summa', 'To\'lov usuli', 'Holati', "To'langan", 'Sana'])
    for o in Order.objects.all():
        ws.append([o.id, o.full_name, o.phone, o.address, int(o.total),
                   o.get_payment_method_display(), o.get_status_display(),
                   'Ha' if o.is_paid else 'Yo\'q', o.created_at.strftime('%d.%m.%Y %H:%M')])
    buf = BytesIO(); wb.save(buf); buf.seek(0)
    resp = HttpResponse(buf.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    resp['Content-Disposition'] = 'attachment; filename="buyurtmalar.xlsx"'
    return resp
