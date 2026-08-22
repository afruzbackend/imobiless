def cart(request):
    return {
        'cart': getattr(request, 'cart', None),
        'coupon_code': request.session.get('coupon_code'),
        'coupon_percent': request.session.get('coupon_percent'),
    }
