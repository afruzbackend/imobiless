import logging

from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from .schemas import get_schema

logger = logging.getLogger(__name__)

# static/img/products/ da chizmasi mavjud kategoriya slug'lari
PLACEHOLDER_SLUGS = {
    'iphone', 'planshet', 'macbook', 'soat', 'quloqchin', 'dyson',
    'playstation', 'rayban-meta', 'whoop', 'atir', 'kamera', 'aksessuar',
}
# Chizmalar o'zgarganda oshiring — brauzer keshini yangilaydi
PLACEHOLDER_VER = '3'


class Brand(models.Model):
    name = models.CharField('Nomi', max_length=80, unique=True)
    slug = models.SlugField('Slug', max_length=90, unique=True, blank=True)
    logo = models.ImageField('Logo', upload_to='brands/', blank=True, null=True)

    class Meta:
        verbose_name = 'Brend'
        verbose_name_plural = 'Brendlar'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField('Nomi', max_length=80, unique=True)
    slug = models.SlugField('Slug', max_length=90, unique=True,
                            help_text='iphone, macbook, quloqchin ... (sxema shu slug bo\'yicha ishlaydi)')
    icon = models.CharField('Ikonka (emoji yoki class)', max_length=40, blank=True)
    image = models.ImageField('Banner rasm', upload_to='categories/', blank=True, null=True)
    order = models.PositiveIntegerField('Tartib', default=0)
    is_active = models.BooleanField('Faol', default=True)

    class Meta:
        verbose_name = 'Kategoriya'
        verbose_name_plural = 'Kategoriyalar'
        ordering = ['order', 'name']

    def get_absolute_url(self):
        return reverse('catalog:category', args=[self.slug])

    @property
    def field_schema(self):
        return get_schema(self.slug)

    @property
    def placeholder_image(self):
        """static/img/products/ dagi monoxrom chizma. Yangi slug uchun umumiy chizma."""
        from django.templatetags.static import static
        slug = self.slug if self.slug in PLACEHOLDER_SLUGS else 'aksessuar'
        return static(f'img/products/{slug}.svg') + f'?v={PLACEHOLDER_VER}'

    @property
    def display_image(self):
        """Kategoriya chipi uchun rasm — yuklangan banner yoki chizma."""
        if self.image:
            return self.image.url
        return self.placeholder_image

    def __str__(self):
        return self.name


class Product(models.Model):
    CONDITION_CHOICES = [
        ('Yangi', 'Yangi'),
        ('Ideal', 'Ideal'),
        ('Yaxshi', 'Yaxshi'),
        ("O'rtacha", "O'rtacha"),
        ('Ishlatilgan', 'Ishlatilgan'),
    ]

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products',
                                 verbose_name='Kategoriya')
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='products', verbose_name='Brend')
    title = models.CharField('Mahsulot nomi', max_length=200)
    slug = models.SlugField('Slug', max_length=220, unique=True, blank=True)

    price = models.DecimalField('Narxi (so\'m)', max_digits=12, decimal_places=0)
    discount_price = models.DecimalField('Chegirma narxi', max_digits=12, decimal_places=0,
                                         null=True, blank=True)

    condition = models.CharField('Holati', max_length=20, choices=CONDITION_CHOICES,
                                 default='Yangi', blank=True)
    color = models.CharField('Rangi', max_length=50, blank=True)
    box_included = models.BooleanField('Karobkasi bor', default=True)
    defects = models.TextField('Kamchiligi', blank=True)

    in_stock = models.BooleanField('Sotuvda bor', default=True)
    installment = models.BooleanField('Nasiyaga beriladi', default=False)

    description = models.TextField('Tavsifi', blank=True)
    image_url = models.URLField('Rasm URL (tashqi)', blank=True,
                                help_text='Agar upload rasm bo\'lmasa, ushbu URL ishlatiladi')
    phone = models.CharField('Telefon raqami', max_length=32, blank=True)
    location = models.CharField('Lokatsiya', max_length=200, blank=True,
                                default='iMobile filiali')

    # Category-specific fields (storage, ram, chip, ssd, bluetooth ...)
    attributes = models.JSONField('Qo\'shimcha xususiyatlar', default=dict, blank=True)

    is_active = models.BooleanField('Faol', default=True)
    is_featured = models.BooleanField('Yangi / Tavsiya', default=False)
    is_bestseller = models.BooleanField("Ko'p sotilgan", default=False)
    views = models.PositiveIntegerField('Ko\'rishlar', default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Mahsulot'
        verbose_name_plural = 'Mahsulotlar'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_active', 'in_stock']),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or 'mahsulot'
            slug = base
            i = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f'{base}-{i}'
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('catalog:product', args=[self.slug])

    @property
    def has_discount(self):
        return self.discount_price is not None and self.discount_price < self.price

    @property
    def final_price(self):
        return self.discount_price if self.has_discount else self.price

    @property
    def discount_percent(self):
        if not self.has_discount:
            return 0
        return round((1 - float(self.discount_price) / float(self.price)) * 100)

    @property
    def primary_image(self):
        img = self.images.first()
        if img:
            return img.image.url
        return self.image_url or None

    @property
    def display_image(self):
        """Kartochkada ko'rsatiladigan rasm — hech qachon bo'sh bo'lmaydi.

        Yuklangan rasm yoki image_url bo'lmasa, kategoriyaning chizmasi qaytariladi.
        """
        return self.primary_image or self.category.placeholder_image

    def spec_rows(self):
        """Human-readable (label, value) pairs for the schema attributes."""
        rows = []
        for field in self.category.field_schema:
            val = self.attributes.get(field['key'])
            if val:
                rows.append((field['label'], val))
        return rows

    def __str__(self):
        return self.title


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField('Rasm', upload_to='products/')
    original = models.ImageField('Asl rasm', upload_to='products/asl/', blank=True, null=True,
                                 editable=False,
                                 help_text='Fon olib tashlashdan oldingi nusxa')
    remove_bg = models.BooleanField('Fonni avtomatik olib tashlash', default=True)
    bg_removed = models.BooleanField(default=False, editable=False)
    alt = models.CharField('Izoh', max_length=120, blank=True)
    order = models.PositiveIntegerField('Tartib', default=0)

    class Meta:
        verbose_name = 'Mahsulot rasmi'
        verbose_name_plural = 'Mahsulot rasmlari'
        ordering = ['order', 'id']

    def save(self, *args, **kwargs):
        """Yangi rasm yuklanganda orqa fonni olib tashlaydi (rembg).

        Ishlov bir marta bajariladi: bg_removed=True bo'lsa qayta ishlanmaydi.
        Xato bo'lsa asl rasm o'zgarishsiz saqlanadi.
        """
        needs_processing = (
            self.remove_bg and not self.bg_removed and bool(self.image)
        )
        if not needs_processing:
            return super().save(*args, **kwargs)

        from .imaging import remove_background

        # Fayl storage'da bo'lishi uchun avval saqlaymiz
        super().save(*args, **kwargs)

        processed = remove_background(self.image)
        if processed is None:
            return

        old_name = self.image.name
        self.original.save(old_name.rsplit('/', 1)[-1], self.image, save=False)
        self.image.save(processed.name, processed, save=False)
        self.bg_removed = True
        super().save(update_fields=['image', 'original', 'bg_removed'])

        # Asl fayl endi products/asl/ da — products/ dagi nusxasi keraksiz
        try:
            self.original.storage.delete(old_name)
        except Exception:
            logger.warning('Eski rasm o\'chirilmadi: %s', old_name, exc_info=True)

    def __str__(self):
        return f'{self.product.title} — rasm'
