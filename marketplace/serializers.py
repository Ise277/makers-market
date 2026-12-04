"""JSON/XML representations for the Part 2 marketplace API."""

from rest_framework import serializers

from .models import Product, Review, Store


class StoreSerializer(serializers.ModelSerializer):
    owner = serializers.StringRelatedField(read_only=True)
    owner_id = serializers.IntegerField(read_only=True)

    class Meta:
        model = Store
        fields = (
            "id",
            "owner",
            "owner_id",
            "name",
            "description",
            "created_at",
        )
        validators = []

    def validate_name(self, name):
        owner = self.context["request"].user
        duplicates = Store.objects.filter(owner=owner, name=name)
        if self.instance:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise serializers.ValidationError(
                "You already have a store with this name."
            )
        return name


class ProductSerializer(serializers.ModelSerializer):
    store = serializers.StringRelatedField(read_only=True)
    store_id = serializers.IntegerField(read_only=True)
    image = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "store",
            "store_id",
            "name",
            "description",
            "price",
            "stock",
            "image",
            "is_active",
            "created_at",
        )
        validators = []

    def validate_name(self, name):
        store = self.context["store"]
        duplicates = Product.objects.filter(store=store, name=name)
        if self.instance:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise serializers.ValidationError(
                "This store already has a product with that name."
            )
        return name


class ReviewSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(read_only=True)
    author = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Review
        fields = (
            "id",
            "product",
            "author",
            "rating",
            "comment",
            "verified",
            "created_at",
        )
        read_only_fields = ("verified", "created_at")
