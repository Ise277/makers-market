"""Buyer-facing transactional emails; no internal/debug data is exposed."""

from django.conf import settings
from django.core.mail import EmailMessage


def send_invoice_email(order):
    lines = [
        f"Order: {order.order_number}",
        f"Date: {order.created_at:%d %B %Y}",
        "",
    ]
    for item in order.items.all():
        lines.append(
            f"{item.quantity} × {item.product_name} "
            f"({item.store_name}) — ${item.line_total:.2f}"
        )
    lines.extend(
        [
            "",
            f"Total: ${order.total:.2f}",
            "",
            "Thank you for shopping at Makers Market.",
        ]
    )
    email = EmailMessage(
        subject="Your Makers Market invoice",
        body="\n".join(lines),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[order.email],
    )
    email.send()


def send_password_reset_email(user, reset_url):
    email = EmailMessage(
        subject="Reset your Makers Market password",
        body=(
            f"Hello {user.username},\n\n"
            "Use the link below to choose a new password. "
            "It expires in 30 minutes and can be used once.\n\n"
            f"{reset_url}\n\n"
            "If you did not request this, you can ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    email.send()
