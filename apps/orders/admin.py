from django.contrib import admin
from .models import Order, OrderItem, NasiyaApplication, Coupon, WishlistItem


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'percent', 'used', 'max_uses', 'is_active', 'expires_at')
    list_filter = ('is_active',)
    search_fields = ('code',)


@admin.register(WishlistItem)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'created_at')
    search_fields = ('user__username', 'product__title')


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'title', 'price', 'qty')
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'phone', 'total', 'payment_method',
                    'status', 'is_paid', 'created_at')
    list_filter = ('status', 'is_paid', 'payment_method')
    list_editable = ('status',)
    search_fields = ('full_name', 'phone', 'id')
    inlines = [OrderItemInline]
    readonly_fields = ('user', 'total', 'created_at')


@admin.register(NasiyaApplication)
class NasiyaAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'phone', 'product', 'months', 'status', 'created_at')
    list_filter = ('status',)
    list_editable = ('status',)
    search_fields = ('full_name', 'phone')
