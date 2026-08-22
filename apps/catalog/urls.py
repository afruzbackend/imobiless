from django.urls import path
from . import views

app_name = 'catalog'

urlpatterns = [
    path('mahsulotlar/', views.product_list, name='product_list'),
    path('qidiruv/', views.search, name='search'),
    path('api/suggest/', views.search_suggest, name='suggest'),
    path('kategoriya/<slug:slug>/', views.category_view, name='category'),
    path('mahsulot/<slug:slug>/', views.product_detail, name='product'),
]
