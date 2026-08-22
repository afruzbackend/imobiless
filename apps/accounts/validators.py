import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class StrongPasswordValidator:
    """Password must have at least one uppercase letter and one digit."""

    def validate(self, password, user=None):
        if not re.search(r'[A-Z]', password):
            raise ValidationError(
                _('Parolda kamida 1 ta katta harf bo\'lishi kerak.'),
                code='password_no_upper',
            )
        if not re.search(r'\d', password):
            raise ValidationError(
                _('Parolda kamida 1 ta raqam bo\'lishi kerak.'),
                code='password_no_digit',
            )

    def get_help_text(self):
        return _('Parol kamida 6 belgi, 1 ta katta harf va 1 ta raqamdan iborat bo\'lishi kerak.')
