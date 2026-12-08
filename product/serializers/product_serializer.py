from rest_framework import serializers

from product.models.category import Category
from product.models.product import Product
from product.serializers.category_serializer import CategorySerializer


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(required=True, many=True)

    class Meta:
        model = Product
        fields = ['title', 'description', 'price', 'active', 'category']

    def validate_category(self, value):
        if not value:
            raise serializers.ValidationError("At least one category is required.")
        return value

    def create(self, validated_data):
        categories_data = validated_data.pop('category')
        product = Product.objects.create(**validated_data)

        for category_data in categories_data:
            category, _ = Category.objects.get_or_create(
                slug=category_data['slug'],
                defaults=category_data,
            )
            product.category.add(category)

        return product