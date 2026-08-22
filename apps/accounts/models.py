import secrets
from datetime import timedelta

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Custom user. Email is required and used for verification."""
    email = models.EmailField('Email', unique=True)
    phone = models.CharField('Telefon', max_length=32, blank=True)
    email_verified = models.BooleanField('Email tasdiqlangan', default=False)

    class Meta(AbstractUser.Meta):
        pass

    def __str__(self):
        return self.username


class EmailCode(models.Model):
    """One-time codes for email verification and password reset."""
    PURPOSE_VERIFY = 'verify'
    PURPOSE_RESET = 'reset'
    PURPOSE_CHOICES = [
        (PURPOSE_VERIFY, 'Email tasdiqlash'),
        (PURPOSE_RESET, 'Parolni tiklash'),
    ]

    MAX_VERIFY_ATTEMPTS = 5  # noto'g'ri kodlar chegarasi

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='email_codes')
    code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=10, choices=PURPOSE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    used = models.BooleanField(default=False)
    attempts = models.PositiveIntegerField('Urinishlar', default=0)

    class Meta:
        verbose_name = 'Email kodi'
        verbose_name_plural = 'Email kodlari'
        ordering = ['-created_at']

    @classmethod
    def generate(cls, user, purpose):
        # Avvalgi ishlatilmagan kodlarni bekor qilish
        cls.objects.filter(user=user, purpose=purpose, used=False).update(used=True)
        # Kriptografik xavfsiz 6 raqamli kod
        code = f'{secrets.randbelow(1_000_000):06d}'
        return cls.objects.create(user=user, code=code, purpose=purpose)

    def is_valid(self):
        if self.used:
            return False
        if self.attempts >= self.MAX_VERIFY_ATTEMPTS:
            return False
        return timezone.now() - self.created_at <= timedelta(minutes=15)

    def record_attempt(self):
        """Noto'g'ri urinishni qayd qilish."""
        self.attempts += 1
        if self.attempts >= self.MAX_VERIFY_ATTEMPTS:
            self.used = True  # Chegaradan oshganda kodni bloklash
        self.save(update_fields=['attempts', 'used'])

    def __str__(self):
        return f'{self.user} · {self.get_purpose_display()} · {self.code}'
