"""Session-backed shopping cart with server-side stock checks."""

from .models import Product


class Cart:
    key = "cart"

    def __init__(self, request):
        self.session = request.session
        raw_cart = request.session.get(self.key, {})
        self.cart = {}
        if isinstance(raw_cart, dict):
            for product_id, quantity in raw_cart.items():
                try:
                    parsed_id = int(product_id)
                    parsed_quantity = int(quantity)
                except (TypeError, ValueError):
                    continue
                if parsed_id > 0 and parsed_quantity > 0:
                    self.cart[str(parsed_id)] = parsed_quantity

    def save(self):
        self.session[self.key] = self.cart
        self.session.modified = True

    def add(self, product, quantity):
        if not product.is_active:
            raise ValueError("This product is not currently available.")
        desired = self.cart.get(str(product.pk), 0) + quantity
        if desired > product.stock:
            raise ValueError(f"Only {product.stock} unit(s) are in stock.")
        self.cart[str(product.pk)] = desired
        self.save()

    def set_quantity(self, product, quantity):
        if not product.is_active:
            raise ValueError("This product is not currently available.")
        if quantity > product.stock:
            raise ValueError(f"Only {product.stock} unit(s) are in stock.")
        self.cart[str(product.pk)] = quantity
        self.save()

    def remove(self, product_id):
        self.cart.pop(str(product_id), None)
        self.save()

    def clear(self):
        self.cart = {}
        self.session.pop(self.key, None)
        self.session.modified = True

    def items(self):
        products = Product.objects.filter(
            pk__in=self.cart.keys(),
            is_active=True,
        ).select_related("store")
        rows = []
        for product in products:
            quantity = self.cart[str(product.pk)]
            rows.append(
                {
                    "product": product,
                    "quantity": quantity,
                    "line_total": product.price * quantity,
                }
            )
        return rows

    @property
    def total(self):
        return sum((row["line_total"] for row in self.items()), 0)

    def __len__(self):
        return sum(self.cart.values())
