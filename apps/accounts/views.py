from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods, require_POST

from .forms import RegisterForm, CodeForm, LoginForm, ForgotForm, ResetForm
from .models import EmailCode
from .emails import send_code_email
from .ratelimit import rate_limit_check, rate_limit_reset

User = get_user_model()


def _issue_code(request, user, purpose):
    """Yangi tasdiqlash kodi yaratib yuborish (rate limiting bilan)."""
    allowed, wait = rate_limit_check(
        request, f'resend:{purpose}',
        max_attempts=3,
        cooldown_seconds=getattr(settings, 'EMAIL_CODE_COOLDOWN_SECONDS', 60),
    )
    if not allowed:
        messages.warning(request, f'Juda ko\'p so\'rov. {wait} soniyadan keyin qaytadan urinib ko\'ring.')
        return None

    ec = EmailCode.generate(user, purpose)
    try:
        send_code_email(user, ec.code, purpose)
    except Exception as exc:
        if settings.DEBUG:
            messages.warning(request, f'Email yuborishda muammo: {exc}')
        else:
            messages.warning(request, 'Email yuborishda muammo yuz berdi. Keyinroq urinib ko\'ring.')
    return ec


@require_http_methods(['GET', 'POST'])
def register(request):
    if request.user.is_authenticated:
        return redirect('pages:home')

    # Ro'yxatdan o'tishga ham rate limit
    if request.method == 'POST':
        allowed, wait = rate_limit_check(request, 'register', max_attempts=5, cooldown_seconds=300)
        if not allowed:
            messages.error(request, f'Juda ko\'p urinish. {wait} soniyadan keyin qaytadan urinib ko\'ring.')
            return redirect('accounts:register')

        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            _issue_code(request, user, EmailCode.PURPOSE_VERIFY)
            request.session['verify_user_id'] = user.id
            messages.info(request, 'Emailingizga tasdiqlash kodi yuborildi.')
            return redirect('accounts:verify')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def verify(request):
    user_id = request.session.get('verify_user_id')
    if not user_id:
        messages.error(request, 'Avval ro\'yxatdan o\'ting.')
        return redirect('accounts:register')
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return redirect('accounts:register')

    if request.method == 'POST':
        # Kodni qayta yuborish
        if 'resend' in request.POST:
            _issue_code(request, user, EmailCode.PURPOSE_VERIFY)
            messages.info(request, 'Yangi kod yuborildi.')
            return redirect('accounts:verify')

        # Kodini tekshirishga rate limit
        allowed, wait = rate_limit_check(
            request, 'verify',
            max_attempts=getattr(settings, 'EMAIL_CODE_MAX_ATTEMPTS', 5),
            cooldown_seconds=getattr(settings, 'EMAIL_CODE_COOLDOWN_SECONDS', 60),
        )
        if not allowed:
            messages.error(request, f'Juda ko\'p noto\'g\'ri urinish. {wait} soniyadan keyin qayta urinib ko\'ring.')
            return render(request, 'accounts/verify.html', {'form': CodeForm(), 'email': user.email})

        form = CodeForm(request.POST)
        if form.is_valid():
            ec = (EmailCode.objects
                  .filter(user=user, purpose=EmailCode.PURPOSE_VERIFY, used=False)
                  .order_by('-created_at')
                  .first())

            if ec and ec.is_valid() and ec.code == form.cleaned_data['code']:
                ec.used = True
                ec.save(update_fields=['used'])
                user.email_verified = True
                user.save(update_fields=['email_verified'])
                request.session.pop('verify_user_id', None)
                rate_limit_reset(request, 'verify')
                login(request, user)
                messages.success(request, 'Email tasdiqlandi. Xush kelibsiz!')
                return redirect('pages:home')

            # Noto'g'ri kod — urinishni qayd qilish
            if ec:
                ec.record_attempt()
            form.add_error('code', 'Kod noto\'g\'ri yoki muddati o\'tgan.')
    else:
        form = CodeForm()
    return render(request, 'accounts/verify.html', {'form': form, 'email': user.email})


@require_http_methods(['GET', 'POST'])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('pages:home')

    if request.method == 'POST':
        # Login rate limiting
        allowed, wait = rate_limit_check(
            request, 'login',
            max_attempts=getattr(settings, 'LOGIN_MAX_ATTEMPTS', 5),
            cooldown_seconds=getattr(settings, 'LOGIN_COOLDOWN_SECONDS', 300),
        )
        if not allowed:
            messages.error(request, f'Juda ko\'p noto\'g\'ri urinish. {wait // 60} daqiqadan keyin qaytadan kiring.')
            return render(request, 'accounts/login.html', {'form': LoginForm()})

        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is None:
                messages.error(request, 'Username yoki parol noto\'g\'ri.')
            elif not user.email_verified and not user.is_staff:
                request.session['verify_user_id'] = user.id
                _issue_code(request, user, EmailCode.PURPOSE_VERIFY)
                messages.info(request, 'Emailingiz tasdiqlanmagan. Kod yuborildi.')
                return redirect('accounts:verify')
            else:
                rate_limit_reset(request, 'login')
                login(request, user)
                # Session fixation himoyasi — yangi session ID
                request.session.cycle_key()
                if not form.cleaned_data['remember']:
                    request.session.set_expiry(0)
                messages.success(request, f'Xush kelibsiz, {user.username}!')
                # Open redirect himoyasi — faqat internal URL'larga ruxsat
                next_url = request.GET.get('next', '')
                if next_url and next_url.startswith('/') and not next_url.startswith('//'):
                    return redirect(next_url)
                return redirect('pages:home')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@require_POST
def logout_view(request):
    """Logout faqat POST orqali — CSRF himoyasi."""
    logout(request)
    messages.info(request, 'Tizimdan chiqdingiz.')
    return redirect('pages:home')


@require_http_methods(['GET', 'POST'])
def forgot(request):
    if request.method == 'POST':
        # Forgot password rate limit
        allowed, wait = rate_limit_check(request, 'forgot', max_attempts=3, cooldown_seconds=300)
        if not allowed:
            messages.info(request, 'Agar bu email mavjud bo\'lsa, tiklash kodi yuborildi.')
            return redirect('accounts:reset')

        form = ForgotForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email'].lower()
            user = User.objects.filter(email__iexact=email).first()
            if user:
                _issue_code(request, user, EmailCode.PURPOSE_RESET)
                request.session['reset_user_id'] = user.id
            # Xuddi shu javob — email mavjudligini oshkor qilmaslik
            messages.info(request, 'Agar bu email mavjud bo\'lsa, tiklash kodi yuborildi.')
            return redirect('accounts:reset')
    else:
        form = ForgotForm()
    return render(request, 'accounts/forgot.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def reset(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('accounts:forgot')
    user = User.objects.filter(id=user_id).first()
    if not user:
        return redirect('accounts:forgot')

    if request.method == 'POST':
        # Reset rate limiting
        allowed, wait = rate_limit_check(
            request, 'reset',
            max_attempts=getattr(settings, 'EMAIL_CODE_MAX_ATTEMPTS', 5),
            cooldown_seconds=getattr(settings, 'EMAIL_CODE_COOLDOWN_SECONDS', 60),
        )
        if not allowed:
            messages.error(request, f'Juda ko\'p urinish. {wait} soniyadan keyin qayta urinib ko\'ring.')
            return render(request, 'accounts/reset.html', {'form': ResetForm(), 'email': user.email})

        form = ResetForm(request.POST)
        if form.is_valid():
            ec = (EmailCode.objects
                  .filter(user=user, purpose=EmailCode.PURPOSE_RESET, used=False)
                  .order_by('-created_at')
                  .first())

            if ec and ec.is_valid() and ec.code == form.cleaned_data['code']:
                ec.used = True
                ec.save(update_fields=['used'])
                user.set_password(form.cleaned_data['password1'])
                user.email_verified = True
                user.save()
                request.session.pop('reset_user_id', None)
                rate_limit_reset(request, 'reset')
                messages.success(request, 'Parol yangilandi. Endi kiring.')
                return redirect('accounts:login')

            if ec:
                ec.record_attempt()
            form.add_error('code', 'Kod noto\'g\'ri yoki muddati o\'tgan.')
    else:
        form = ResetForm()
    return render(request, 'accounts/reset.html', {'form': form, 'email': user.email})


@login_required
def profile(request):
    return render(request, 'accounts/profile.html')
