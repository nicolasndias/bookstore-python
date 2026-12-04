from rest_framework import serializers

from order.models import Order
from product.models import Category, Product
from product.serializers.product_serializer import ProductSerializer


class OrderSerializer(serializers.ModelSerializer):
    product = ProductSerializer(required=True, many=True)
    total = serializers.SerializerMethodField()

    def get_total(self, instance):
        return sum([product.price for product in instance.product.all()])

    class Meta:
        model = Order
        fields = ['product', 'total', 'user']

    def validate_product(self, value):
        if not value:
            raise serializers.ValidationError("At least one product is required.")
        return value

    def create(self, validated_data):
        products_data = validated_data.pop('product')
        order = Order.objects.create(**validated_data)

        for product_data in products_data:
            categories_data = product_data.pop('category')
            product = Product.objects.create(**product_data)

            for category_data in categories_data:
                category, _ = Category.objects.get_or_create(
                    slug=category_data['slug'],
                    defaults=category_data,
                )
                product.category.add(category)

            order.product.add(product)

        return order