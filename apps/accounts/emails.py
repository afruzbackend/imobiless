from django.conf import settings
from django.core.mail import send_mail


def send_code_email(user, code, purpose):
    if purpose == 'reset':
        subject = 'iMobile — parolni tiklash kodi'
        action = 'parolingizni tiklash'
    else:
        subject = 'iMobile — email tasdiqlash kodi'
        action = 'emailingizni tasdiqlash'

    message = (
        f'Assalomu alaykum, {user.username}!\n\n'
        f'iMobile saytida {action} uchun kod:\n\n'
        f'    {code}\n\n'
        f'Kod 15 daqiqa amal qiladi. Agar bu siz bo\'lmasangiz, xabarni e\'tiborsiz qoldiring.\n\n'
        f'— iMobile jamoasi'
    )
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )
