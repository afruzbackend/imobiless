from django import forms
from .models import Order, NasiyaApplication

INPUT = 'form-input'


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'phone', 'address', 'note', 'payment_method']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'Ism Familiya'}),
            'phone': forms.TextInput(attrs={'class': INPUT, 'placeholder': '+998 __ ___ __ __'}),
            'address': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'Yetkazib berish manzili (ixtiyoriy)'}),
            'note': forms.Textarea(attrs={'class': INPUT, 'rows': 2, 'placeholder': 'Izoh (ixtiyoriy)'}),
            'payment_method': forms.RadioSelect(),
        }


class NasiyaForm(forms.ModelForm):
    class Meta:
        model = NasiyaApplication
        fields = ['full_name', 'phone', 'passport', 'months', 'note']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'Ism Familiya'}),
            'phone': forms.TextInput(attrs={'class': INPUT, 'placeholder': '+998 __ ___ __ __'}),
            'passport': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'AA 1234567'}),
            'months': forms.Select(attrs={'class': INPUT},
                                   choices=[(3, '3 oy'), (6, '6 oy'), (9, '9 oy'), (12, '12 oy')]),
            'note': forms.Textarea(attrs={'class': INPUT, 'rows': 2, 'placeholder': 'Izoh (ixtiyoriy)'}),
        }
