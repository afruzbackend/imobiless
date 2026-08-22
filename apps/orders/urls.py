from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('pay/<int:order_id>/', views.pay, name='pay'),
    path('success/<int:order_id>/', views.success, name='success'),
    path('mine/', views.order_list, name='list'),
    path('nasiya/<int:product_id>/', views.nasiya_apply, name='nasiya'),

    # Wishlist
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.wishlist_toggle, name='wishlist_toggle'),

    # Compare
    path('compare/', views.compare_view, name='compare'),
    path('compare/add/<int:product_id>/', views.compare_add, name='compare_add'),
    path('compare/remove/<int:product_id>/', views.compare_remove, name='compare_remove'),

    # Coupon
    path('coupon/apply/', views.coupon_apply, name='coupon_apply'),
]
