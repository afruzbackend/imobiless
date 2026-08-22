from django.conf import settings
from .models import Category


def catalog_globals(request):
    wishlist_ids = set()
    if getattr(request, 'user', None) and request.user.is_authenticated:
        wishlist_ids = set(request.user.wishlist.values_list('product_id', flat=True))
    compare_ids = set(request.session.get('compare_ids', []) or [])
    return {
        'nav_categories': Category.objects.filter(is_active=True),
        'store': settings.STORE,
        'wishlist_ids': wishlist_ids,
        'compare_ids': compare_ids,
    }
