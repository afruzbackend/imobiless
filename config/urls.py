from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from django.views.generic import TemplateView

from apps.pages.sitemaps import StaticSitemap, ProductSitemap, CategorySitemap

sitemaps_dict = {
    'static': StaticSitemap,
    'products': ProductSitemap,
    'categories': CategorySitemap,
}

admin.site.site_header = 'iMobile Boshqaruv'
admin.site.site_title = 'iMobile Admin'
admin.site.index_title = 'Boshqaruv paneli'


def custom_404(request, *args, **kwargs):
    return render(request, '404.html', status=404)


def custom_500(request, *args, **kwargs):
    return render(request, '500.html', status=500)


handler404 = custom_404
handler500 = custom_500

urlpatterns = [
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps_dict}, name='sitemap'),
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),
    path('boshqaruv/', admin.site.urls),
    # Yashirin management panel — public UI'da ko'rinmaydi
    path('im-panel-k9r4/', include('apps.dashboard.urls')),
    path('hisob/', include('apps.accounts.urls')),
    path('savat/', include('apps.cart.urls')),
    path('buyurtma/', include('apps.orders.urls')),
    path('', include('apps.catalog.urls')),
    path('', include('apps.pages.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # DEBUG rejimida ham chiroyli 404'ni ko'rsatish uchun catch-all
    urlpatterns += [re_path(r'^.*$', custom_404)]
