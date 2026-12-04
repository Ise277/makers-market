"""Validated forms for accounts, inventory, carts, and reviews."""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Product, Review, Store


class RegistrationForm(UserCreationForm):
    email = forms.EmailField()
    account_type = forms.ChoiceField(
        choices=(("buyer", "Buyer"), ("vendor", "Vendor")),
        widget=forms.RadioSelect,
        help_text="Choose the tools you need. You cannot change this yourself later.",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
        )

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account already uses this email.")
        return email


class StoreForm(forms.ModelForm):
    def __init__(self, *args, owner=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.owner = owner

    class Meta:
        model = Store
        fields = ("name", "description")
        widgets = {
            "name": forms.TextInput(attrs={"autofocus": True}),
            "description": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_name(self):
        name = self.cleaned_data["name"]
        duplicates = Store.objects.filter(owner=self.owner, name=name)
        if self.instance.pk:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise forms.ValidationError("You already have a store with this name.")
        return name


class ProductForm(forms.ModelForm):
    def __init__(self, *args, store=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.store = store

    class Meta:
        model = Product
        fields = ("name", "description", "price", "stock", "image", "is_active")
        widgets = {
            "name": forms.TextInput(attrs={"autofocus": True}),
            "description": forms.Textarea(attrs={"rows": 6}),
            "price": forms.NumberInput(attrs={"min": "0.01", "step": "0.01"}),
            "stock": forms.NumberInput(attrs={"min": "0", "step": "1"}),
        }

    def clean_name(self):
        name = self.cleaned_data["name"]
        duplicates = Product.objects.filter(store=self.store, name=name)
        if self.instance.pk:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise forms.ValidationError("This store already has a product with this name.")
        return name


class CartQuantityForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, max_value=999)


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "comment")
        widgets = {
            "rating": forms.RadioSelect(choices=((5, "5"), (4, "4"), (3, "3"), (2, "2"), (1, "1"))),
            "comment": forms.Textarea(
                attrs={"rows": 5, "placeholder": "What should other buyers know?"}
            ),
        }


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={"autofocus": True, "autocomplete": "email"}
        )
    )
