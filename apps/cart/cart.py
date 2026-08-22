"""Session-based shopping cart."""
from decimal import Decimal

from apps.catalog.models import Product

CART_SESSION_KEY = 'cart'


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(CART_SESSION_KEY)
        if cart is None:
            cart = self.session[CART_SESSION_KEY] = {}
        self.cart = cart

    def save(self):
        self.session[CART_SESSION_KEY] = self.cart
        self.session.modified = True

    def add(self, product, qty=1, replace=False):
        pid = str(product.id)
        if pid not in self.cart:
            self.cart[pid] = {'qty': 0}
        if replace:
            self.cart[pid]['qty'] = qty
        else:
            self.cart[pid]['qty'] += qty
        if self.cart[pid]['qty'] < 1:
            self.cart[pid]['qty'] = 1
        self.save()

    def remove(self, product):
        pid = str(product.id)
        if pid in self.cart:
            del self.cart[pid]
            self.save()

    def clear(self):
        self.session[CART_SESSION_KEY] = {}
        self.session.modified = True

    def __iter__(self):
        ids = self.cart.keys()
        products = Product.objects.filter(id__in=ids).select_related('category', 'brand')
        for product in products:
            item = self.cart[str(product.id)]
            price = product.final_price
            yield {
                'product': product,
                'qty': item['qty'],
                'price': price,
                'total': price * item['qty'],
            }

    def __len__(self):
        return sum(item['qty'] for item in self.cart.values())

    @property
    def total(self):
        total = Decimal('0')
        for row in self:
            total += row['total']
        return total

    @property
    def original_total(self):
        total = Decimal('0')
        products = Product.objects.filter(id__in=self.cart.keys())
        for p in products:
            total += p.price * self.cart[str(p.id)]['qty']
        return total

    @property
    def savings(self):
        return self.original_total - self.total
