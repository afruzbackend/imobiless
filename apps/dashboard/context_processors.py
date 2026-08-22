from apps.orders.models import Order, NasiyaApplication


def dashboard_counts(request):
    if not request.path.startswith('/panel/'):
        return {}
    if not getattr(request.user, 'is_staff', False):
        return {}
    return {
        'new_orders': Order.objects.filter(status='new').count(),
        'nasiya_new': NasiyaApplication.objects.filter(status='new').count(),
    }
