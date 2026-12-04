"""Small presentation helpers."""

from django import template

register = template.Library()


@register.filter
def currency(value):
    return f"${value:.2f}"


@register.filter
def stars(value):
    return "★" * value + "☆" * (5 - value)
