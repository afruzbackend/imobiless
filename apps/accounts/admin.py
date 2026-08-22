from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group

from .models import User, EmailCode


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Super admins (is_superuser) can add new admins. Staff manage catalog/orders."""
    list_display = ('username', 'email', 'email_verified', 'is_staff', 'is_superuser', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'email_verified', 'is_active')
    search_fields = ('username', 'email', 'phone')

    fieldsets = BaseUserAdmin.fieldsets + (
        ('iMobile', {'fields': ('phone', 'email_verified')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'is_staff', 'is_superuser'),
        }),
    )

    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_staff

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Non-superuser staff shouldn't manage other admins
        if not request.user.is_superuser:
            return qs.filter(is_staff=False)
        return qs


@admin.register(EmailCode)
class EmailCodeAdmin(admin.ModelAdmin):
    list_display = ('user', 'purpose', 'code', 'used', 'created_at')
    list_filter = ('purpose', 'used')
    search_fields = ('user__username', 'user__email')


admin.site.unregister(Group)
