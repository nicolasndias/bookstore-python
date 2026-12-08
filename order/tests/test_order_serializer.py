from django.test import TestCase

from order.factories import OrderFactory, UserFactory
from order.models import Order
from order.serializers import OrderSerializer
from product.factories import ProductFactory


class TestOrderSerializer(TestCase):
    def setUp(self):
        self.user = UserFactory()
        self.valid_data = {
            "user": self.user.id,
            "product": [
                {
                    "title": "Teclado",
                    "description": "Teclado mecânico",
                    "price": 150,
                    "active": True,
                    "category": [
                        {
                            "title": "Eletrônicos",
                            "slug": "eletronicos",
                            "description": "Produtos eletrônicos",
                            "active": True,
                        }
                    ],
                }
            ],
        }

    def test_order_serializer_accepts_valid_data(self):
        serializer = OrderSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_order_serializer_creates_object_and_calculates_total(self):
        serializer = OrderSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        order = serializer.save()

        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.product.count(), 1)
        self.assertEqual(serializer.data["total"], 150)

    def test_order_serializer_returns_expected_fields_and_total(self):
        product1 = ProductFactory(price=100)
        product2 = ProductFactory(price=50)
        order = OrderFactory(product=[product1, product2])

        serializer = OrderSerializer(order)

        self.assertEqual(set(serializer.data.keys()), {"product", "total", "user"})
        self.assertEqual(serializer.data["total"], 150)
        self.assertEqual(len(serializer.data["product"]), 2)

    def test_order_serializer_requires_user_and_products(self):
        data_without_user = self.valid_data.copy()
        data_without_user.pop("user")
        serializer_user = OrderSerializer(data=data_without_user)
        self.assertFalse(serializer_user.is_valid())
        self.assertIn("user", serializer_user.errors)

        data_empty_products = self.valid_data.copy()
        data_empty_products["product"] = []
        serializer_prod = OrderSerializer(data=data_empty_products)
        self.assertFalse(serializer_prod.is_valid())
        self.assertIn("product", serializer_prod.errors)

    def test_order_serializer_rejects_nonexistent_user(self):
        invalid_data = self.valid_data.copy()
        invalid_data["user"] = 99999

        serializer = OrderSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("user", serializer.errors)