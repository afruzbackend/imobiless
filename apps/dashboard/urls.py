from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),

    # Mahsulotlar
    path('mahsulotlar/', views.product_list, name='products'),
    path('mahsulotlar/qoshish/', views.product_create, name='product_create'),
    path('mahsulotlar/<int:pk>/', views.product_edit, name='product_edit'),
    path('mahsulotlar/<int:pk>/ochirish/', views.product_delete, name='product_delete'),

    # Kategoriyalar
    path('kategoriyalar/', views.category_list, name='categories'),
    path('kategoriyalar/qoshish/', views.category_create, name='category_create'),
    path('kategoriyalar/<int:pk>/', views.category_edit, name='category_edit'),

    # Brendlar
    path('brendlar/', views.brand_list, name='brands'),
    path('brendlar/qoshish/', views.brand_create, name='brand_create'),
    path('brendlar/<int:pk>/', views.brand_edit, name='brand_edit'),

    # Buyurtmalar
    path('buyurtmalar/', views.order_list, name='orders'),
    path('buyurtmalar/<int:pk>/', views.order_detail, name='order_detail'),

    # Nasiya
    path('nasiya/', views.nasiya_list, name='nasiya'),
    path('nasiya/<int:pk>/yangilash/', views.nasiya_update, name='nasiya_update'),

    # Foydalanuvchilar
    path('foydalanuvchilar/', views.user_list, name='users'),

    # Excel export
    path('eksport/mahsulotlar.xlsx', views.export_products, name='export_products'),
    path('eksport/buyurtmalar.xlsx', views.export_orders, name='export_orders'),
]
