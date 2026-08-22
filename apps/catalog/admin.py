from django import forms
from django.contrib import admin
from django.utils.html import format_html

from .models import Brand, Category, Product, ProductImage


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3
    fields = ('image', 'preview', 'alt', 'order')
    readonly_fields = ('preview',)

    def preview(self, obj):
        if obj and obj.image:
            return format_html('<img src="{}" style="height:60px;border-radius:6px">', obj.image.url)
        return '—'
    preview.short_description = 'Ko\'rinishi'


def _attr_field_name(key):
    return f'attr__{key}'


class ProductAdminForm(forms.ModelForm):
    """Adds category-specific fields dynamically based on the chosen category."""

    class Meta:
        model = Product
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        category = self._resolve_category()
        self._schema_keys = []
        if category:
            attrs = {}
            if self.instance and self.instance.pk:
                attrs = self.instance.attributes or {}
            for field in category.field_schema:
                fname = _attr_field_name(field['key'])
                self._schema_keys.append((fname, field['key']))
                initial = attrs.get(field['key'], '')
                widget_attrs = {'class': 'vTextField'}
                if field['type'] == 'select':
                    choices = [('', '— tanlang —')] + [(c, c) for c in field.get('choices', [])]
                    self.fields[fname] = forms.ChoiceField(
                        label=field['label'], required=False, choices=choices, initial=initial)
                elif field['type'] == 'number':
                    self.fields[fname] = forms.CharField(
                        label=field['label'], required=False, initial=initial,
                        widget=forms.TextInput(attrs=widget_attrs))
                elif field['type'] == 'bool':
                    self.fields[fname] = forms.BooleanField(
                        label=field['label'], required=False, initial=bool(initial))
                else:
                    self.fields[fname] = forms.CharField(
                        label=field['label'], required=False, initial=initial,
                        widget=forms.TextInput(attrs=widget_attrs))

    def _resolve_category(self):
        # priority: submitted data > existing instance
        if self.data.get('category'):
            from .models import Category
            try:
                return Category.objects.get(pk=self.data.get('category'))
            except (Category.DoesNotExist, ValueError):
                return None
        if self.instance and self.instance.pk:
            return self.instance.category
        return None

    def save(self, commit=True):
        obj = super().save(commit=False)
        attrs = dict(obj.attributes or {})
        for fname, key in self._schema_keys:
            attrs[key] = self.cleaned_data.get(fname, '')
        obj.attributes = attrs
        if commit:
            obj.save()
        return obj


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductAdminForm
    inlines = [ProductImageInline]
    list_display = ('title', 'category', 'brand', 'price_display', 'in_stock',
                    'installment', 'is_active', 'is_featured', 'created_at')
    list_filter = ('category', 'brand', 'in_stock', 'installment', 'is_active',
                   'is_featured', 'is_bestseller', 'condition')
    list_editable = ('in_stock', 'is_active', 'is_featured')
    search_fields = ('title', 'description', 'brand__name')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('views', 'created_at', 'updated_at')
    save_on_top = True

    fieldsets = (
        ('Asosiy', {
            'fields': ('category', 'brand', 'title', 'slug', 'description'),
            'description': "Kategoriyani tanlab «Saqlash va tahrirni davom ettirish»ni bossangiz, "
                           "shu kategoriyaga xos maydonlar (xotira, RAM, chip...) paydo bo'ladi.",
        }),
        ('Narx', {'fields': ('price', 'discount_price', 'installment', 'in_stock')}),
        ('Holati', {'fields': ('condition', 'color', 'box_included', 'defects')}),
        ('Aloqa', {'fields': ('phone', 'location')}),
        ('Ko\'rsatish', {'fields': ('is_active', 'is_featured', 'is_bestseller')}),
        ('Statistika', {'fields': ('views', 'created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

    def get_form(self, request, obj=None, change=False, **kwargs):
        # The attr__* fields are added dynamically in the form's __init__, so
        # they are NOT model fields — strip them from the factory's field list
        # to avoid "Unknown field(s)"; the fieldsets still render them.
        if kwargs.get('fields'):
            kwargs['fields'] = [f for f in kwargs['fields'] if not f.startswith('attr__')]
        return super().get_form(request, obj, change=change, **kwargs)

    def get_fieldsets(self, request, obj=None):
        fieldsets = list(super().get_fieldsets(request, obj))
        # Inject the category-specific attribute fields as their own section
        if obj is not None and obj.category_id:
            attr_fields = [f'attr__{f["key"]}' for f in obj.category.field_schema]
            if attr_fields:
                fieldsets.insert(2, (f'{obj.category.name} — xususiyatlari',
                                     {'fields': attr_fields}))
        return fieldsets

    def price_display(self, obj):
        if obj.has_discount:
            return format_html('<s>{}</s> <b>{}</b>', f'{obj.price:,.0f}', f'{obj.discount_price:,.0f}')
        return f'{obj.price:,.0f}'
    price_display.short_description = 'Narxi'
