"""Small, shared navigation context."""


def navigation(request):
    user = request.user
    is_authenticated = user.is_authenticated
    cart = request.session.get("cart", {})
    try:
        cart_count = sum(max(0, int(value)) for value in cart.values())
    except (AttributeError, TypeError, ValueError):
        cart_count = 0
    return {
        "is_buyer": (
            is_authenticated and user.groups.filter(name="Buyers").exists()
        ),
        "is_vendor": (
            is_authenticated and user.groups.filter(name="Vendors").exists()
        ),
        "cart_count": cart_count,
    }
