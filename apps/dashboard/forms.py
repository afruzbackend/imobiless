from django import forms

from apps.catalog.models import Product, Category, Brand, ProductImage
from apps.orders.models import Order, NasiyaApplication

W = 'dash-input'
SEL = 'dash-select'


class ProductForm(forms.ModelForm):
    sketchfab_id = forms.CharField(
        label='Sketchfab 3D model ID (ixtiyoriy)', required=False,
        widget=forms.TextInput(attrs={'class': W, 'placeholder': 'masalan: d56dac0a5e2849f19f51a4b788c4d142'}))

    class Meta:
        model = Product
        fields = [
            'category', 'brand', 'title', 'slug', 'description',
            'image_url',
            'price', 'discount_price', 'installment', 'in_stock',
            'condition', 'color', 'box_included', 'defects',
            'phone', 'location',
            'is_active', 'is_featured', 'is_bestseller',
        ]
        widgets = {
            'category': forms.Select(attrs={'class': SEL, 'id': 'id_category'}),
            'brand': forms.Select(attrs={'class': SEL}),
            'title': forms.TextInput(attrs={'class': W, 'placeholder': 'Mahsulot nomi', 'id': 'id_title'}),
            'slug': forms.TextInput(attrs={'class': W, 'placeholder': "Bo'sh qoldiring — avtomatik yaratiladi", 'id': 'id_slug'}),
            'description': forms.Textarea(attrs={'class': W, 'rows': 3}),
            'image_url': forms.URLInput(attrs={'class': W, 'placeholder': 'https://... (Google Images yoki Apple CDN)', 'id': 'id_image_url'}),
            'price': forms.NumberInput(attrs={'class': W, 'placeholder': "Narx (so'm)", 'id': 'id_price'}),
            'discount_price': forms.NumberInput(attrs={'class': W, 'placeholder': 'Chegirma narx', 'id': 'id_discount_price'}),
            'condition': forms.Select(attrs={'class': SEL}),
            'color': forms.TextInput(attrs={'class': W, 'placeholder': 'Rangi'}),
            'defects': forms.Textarea(attrs={'class': W, 'rows': 2, 'placeholder': 'Kamchiligi'}),
            'phone': forms.TextInput(attrs={'class': W, 'placeholder': '+998...'}),
            'location': forms.TextInput(attrs={'class': W}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Sketchfab ID initial value
        if self.instance and self.instance.pk:
            self.fields['sketchfab_id'].initial = (self.instance.attributes or {}).get('sketchfab_id', '')
        # Dinamik attribute fieldlar
        self.attr_keys = []
        category = None
        if self.data.get('category'):
            try:
                category = Category.objects.get(pk=self.data['category'])
            except (Category.DoesNotExist, ValueError):
                pass
        elif self.instance and self.instance.pk:
            category = self.instance.category

        if category:
            attrs = (self.instance.attributes or {}) if self.instance and self.instance.pk else {}
            for field in category.field_schema:
                fname = f'attr__{field["key"]}'
                self.attr_keys.append((fname, field['key']))
                initial = attrs.get(field['key'], '')
                ftype = field.get('type', 'text')
                if ftype == 'select':
                    choices = [('', '— tanlang —')] + [(c, c) for c in field.get('choices', [])]
                    self.fields[fname] = forms.ChoiceField(
                        label=field['label'], required=False, choices=choices, initial=initial,
                        widget=forms.Select(attrs={'class': SEL}))
                elif ftype == 'number':
                    w_attrs = {'class': W, 'maxlength': '3'}
                    if 'min' in field: w_attrs['min'] = field['min']
                    if 'max' in field: w_attrs['max'] = field['max']
                    if 'step' in field: w_attrs['step'] = field['step']
                    self.fields[fname] = forms.IntegerField(
                        label=field['label'], required=False, initial=initial,
                        min_value=field.get('min'), max_value=field.get('max'),
                        widget=forms.NumberInput(attrs=w_attrs))
                else:
                    self.fields[fname] = forms.CharField(
                        label=field['label'], required=False, initial=initial,
                        widget=forms.TextInput(attrs={'class': W}))

    def save(self, commit=True):
        obj = super().save(commit=False)
        attrs = dict(obj.attributes or {})
        for fname, key in self.attr_keys:
            attrs[key] = self.cleaned_data.get(fname, '')
        # Sketchfab ID
        sfab = (self.cleaned_data.get('sketchfab_id') or '').strip()
        if sfab:
            attrs['sketchfab_id'] = sfab
        else:
            attrs.pop('sketchfab_id', None)
        obj.attributes = attrs
        if commit:
            obj.save()
        return obj


class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ['image', 'remove_bg', 'alt', 'order']
        widgets = {
            'image': forms.ClearableFileInput(attrs={'class': 'dash-file js-bg-file'}),
            'remove_bg': forms.CheckboxInput(attrs={'class': 'dash-check'}),
            'alt': forms.TextInput(attrs={'class': W, 'placeholder': 'Izoh'}),
            'order': forms.NumberInput(attrs={'class': W, 'style': 'width:70px'}),
        }
        help_texts = {
            'remove_bg': 'Yuklashda orqa fon avtomatik olib tashlanadi (5-10 sekund)',
        }


ProductImageFormSet = forms.inlineformset_factory(
    Product, ProductImage, form=ProductImageForm, extra=3, can_delete=True,
)


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug', 'icon', 'image', 'order', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': W}),
            'slug': forms.TextInput(attrs={'class': W}),
            'icon': forms.TextInput(attrs={'class': W, 'placeholder': '📱'}),
            'image': forms.ClearableFileInput(attrs={'class': 'dash-file'}),
            'order': forms.NumberInput(attrs={'class': W, 'style': 'width:80px'}),
        }


class BrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = ['name', 'slug', 'logo']
        widgets = {
            'name': forms.TextInput(attrs={'class': W}),
            'slug': forms.TextInput(attrs={'class': W}),
            'logo': forms.ClearableFileInput(attrs={'class': 'dash-file'}),
        }


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status']
        widgets = {'status': forms.Select(attrs={'class': SEL})}


class NasiyaStatusForm(forms.ModelForm):
    class Meta:
        model = NasiyaApplication
        fields = ['status']
        widgets = {'status': forms.Select(attrs={'class': SEL})}
