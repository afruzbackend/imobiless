from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def staff_required(view_func):
    """Faqat is_staff=True foydalanuvchilarga ruxsat."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Avval tizimga kiring.')
            return redirect('accounts:login')
        if not request.user.is_staff:
            messages.error(request, 'Sizda admin huquqi yo\'q.')
            return redirect('pages:home')
        return view_func(request, *args, **kwargs)
    return _wrapped
