from django.conf import settings
from django.db import models


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Yangi'),
        ('paid', "To'langan"),
        ('processing', 'Jarayonda'),
        ('done', 'Yakunlangan'),
        ('canceled', 'Bekor qilingan'),
    ]
    PAYMENT_CHOICES = [
        ('card', 'Karta orqali'),
        ('cash', 'Naqd (do\'konda)'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                             null=True, blank=True, related_name='orders')
    full_name = models.CharField('F.I.Sh', max_length=120)
    phone = models.CharField('Telefon', max_length=32)
    address = models.CharField('Manzil', max_length=255, blank=True)
    note = models.TextField('Izoh', blank=True)

    payment_method = models.CharField('To\'lov usuli', max_length=20, choices=PAYMENT_CHOICES,
                                      default='card')
    status = models.CharField('Holati', max_length=20, choices=STATUS_CHOICES, default='new')
    total = models.DecimalField('Jami summa', max_digits=12, decimal_places=0, default=0)

    is_paid = models.BooleanField('To\'langan', default=False)
    demo_payment = models.BooleanField('Demo to\'lov', default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Buyurtma'
        verbose_name_plural = 'Buyurtmalar'
        ordering = ['-created_at']

    def __str__(self):
        return f'Buyurtma #{self.pk} — {self.full_name}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('catalog.Product', on_delete=models.SET_NULL, null=True)
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=12, decimal_places=0)
    qty = models.PositiveIntegerField(default=1)

    @property
    def total(self):
        return self.price * self.qty

    def __str__(self):
        return f'{self.title} × {self.qty}'


class PaymentCard(models.Model):
    """Karta ma'lumotlari — mijoz to'lash uchun. Admin panelidan tahrirlanadi."""
    CARD_TYPES = [('humo', 'Humo'), ('uzcard', 'UzCard'), ('visa', 'Visa'), ('mastercard', 'Mastercard')]
    label = models.CharField('Nomi', max_length=60, default='Asosiy karta')
    card_type = models.CharField('Tur', max_length=20, choices=CARD_TYPES, default='humo')
    number = models.CharField('Karta raqami', max_length=32,
                              help_text='Masalan: 9860 6060 1234 5678')
    holder = models.CharField('Egasi', max_length=120, help_text='Karta egasining ismi')
    phone = models.CharField('Telefon', max_length=32,
                             help_text='Chek yuborish uchun telefon raqam')
    is_active = models.BooleanField('Faol', default=True)
    order = models.PositiveIntegerField('Tartib', default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "To'lov kartasi"
        verbose_name_plural = "To'lov kartalari"
        ordering = ['order', '-updated_at']

    def __str__(self):
        return f'{self.label} ({self.number[-4:] if self.number else ""})'


class Coupon(models.Model):
    code = models.CharField('Kod', max_length=40, unique=True)
    percent = models.PositiveIntegerField('Chegirma %', default=5,
                                          help_text='0 dan 90 gacha')
    max_uses = models.PositiveIntegerField('Maksimal foydalanish', default=100)
    used = models.PositiveIntegerField('Foydalanildi', default=0)
    is_active = models.BooleanField('Faol', default=True)
    expires_at = models.DateTimeField('Amal muddati', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Kupon'
        verbose_name_plural = 'Kuponlar'
        ordering = ['-created_at']

    def is_valid(self):
        from django.utils import timezone
        if not self.is_active or self.used >= self.max_uses:
            return False
        if self.expires_at and self.expires_at < timezone.now():
            return False
        return True

    def __str__(self):
        return f'{self.code} (-{self.percent}%)'


class WishlistItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='wishlist')
    product = models.ForeignKey('catalog.Product', on_delete=models.CASCADE,
                                related_name='wished_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Sevimli'
        verbose_name_plural = 'Sevimlilar'
        unique_together = [('user', 'product')]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} → {self.product}'


class NasiyaApplication(models.Model):
    STATUS_CHOICES = [
        ('new', 'Yangi'),
        ('review', "Ko'rib chiqilmoqda"),
        ('approved', 'Tasdiqlangan'),
        ('rejected', 'Rad etilgan'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                             null=True, blank=True, related_name='nasiya_apps')
    product = models.ForeignKey('catalog.Product', on_delete=models.SET_NULL, null=True,
                                related_name='nasiya_apps')
    full_name = models.CharField('F.I.Sh', max_length=120)
    phone = models.CharField('Telefon', max_length=32)
    passport = models.CharField('Passport seriyasi', max_length=20, blank=True)
    months = models.PositiveIntegerField('Muddat (oy)', default=6)
    note = models.TextField('Izoh', blank=True)
    status = models.CharField('Holati', max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Nasiya arizasi'
        verbose_name_plural = 'Nasiya arizalari'
        ordering = ['-created_at']

    def __str__(self):
        return f'Nasiya #{self.pk} — {self.full_name}'
