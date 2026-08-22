from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

User = get_user_model()


BASE_INPUT = 'form-input'


class RegisterForm(forms.Form):
    username = forms.CharField(
        label='Username',
        max_length=150,
        widget=forms.TextInput(attrs={'class': BASE_INPUT, 'placeholder': 'foydalanuvchi_nomi', 'autofocus': True}),
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': BASE_INPUT, 'placeholder': 'siz@example.com'}),
    )
    password1 = forms.CharField(
        label='Parol',
        widget=forms.PasswordInput(attrs={'class': BASE_INPUT, 'placeholder': '••••••••'}),
        help_text='Kamida 6 belgi, 1 katta harf va 1 raqam.',
    )
    password2 = forms.CharField(
        label='Parolni tasdiqlang',
        widget=forms.PasswordInput(attrs={'class': BASE_INPUT, 'placeholder': '••••••••'}),
    )

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if not username:
            raise ValidationError('Username bo\'sh bo\'lmasin.')
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError('Bu username band. Boshqasini tanlang.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('Bu email allaqachon ro\'yxatdan o\'tgan.')
        return email

    def clean_password1(self):
        password = self.cleaned_data['password1']
        validate_password(password)
        return password

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get('password1'), cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Parollar mos kelmadi.')
        return cleaned

    def save(self):
        user = User(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            is_active=True,
            email_verified=False,
        )
        user.set_password(self.cleaned_data['password1'])
        user.save()
        return user


class CodeForm(forms.Form):
    code = forms.CharField(
        label='Tasdiqlash kodi',
        max_length=6,
        widget=forms.TextInput(attrs={
            'class': BASE_INPUT + ' code-input', 'placeholder': '000000',
            'inputmode': 'numeric', 'autocomplete': 'one-time-code', 'autofocus': True,
        }),
    )


class LoginForm(forms.Form):
    username = forms.CharField(
        label='Username',
        widget=forms.TextInput(attrs={'class': BASE_INPUT, 'placeholder': 'username', 'autofocus': True}),
    )
    password = forms.CharField(
        label='Parol',
        widget=forms.PasswordInput(attrs={'class': BASE_INPUT, 'placeholder': '••••••••'}),
    )
    remember = forms.BooleanField(label='Meni eslab qol', required=False)


class ForgotForm(forms.Form):
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': BASE_INPUT, 'placeholder': 'siz@example.com', 'autofocus': True}),
    )


class ResetForm(forms.Form):
    code = forms.CharField(
        label='Tasdiqlash kodi',
        max_length=6,
        widget=forms.TextInput(attrs={'class': BASE_INPUT + ' code-input', 'placeholder': '000000',
                                       'inputmode': 'numeric'}),
    )
    password1 = forms.CharField(
        label='Yangi parol',
        widget=forms.PasswordInput(attrs={'class': BASE_INPUT, 'placeholder': '••••••••'}),
    )
    password2 = forms.CharField(
        label='Yangi parolni tasdiqlang',
        widget=forms.PasswordInput(attrs={'class': BASE_INPUT, 'placeholder': '••••••••'}),
    )

    def clean_password1(self):
        password = self.cleaned_data['password1']
        validate_password(password)
        return password

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get('password1'), cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Parollar mos kelmadi.')
        return cleaned
