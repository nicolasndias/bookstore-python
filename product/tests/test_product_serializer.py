from django.test import TestCase

from product.factories import CategoryFactory, ProductFactory
from product.models import Category, Product
from product.serializers import ProductSerializer


class TestProductSerializer(TestCase):
    def setUp(self):
        self.valid_data = {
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

    def test_product_serializer_accepts_valid_data(self):
        serializer = ProductSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_product_serializer_creates_object_with_categories(self):
        serializer = ProductSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        product = serializer.save()

        self.assertEqual(Product.objects.count(), 1)
        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(product.title, "Teclado")
        self.assertEqual(product.category.first().slug, "eletronicos")

    def test_product_serializer_returns_expected_fields_and_relationship(self):
        category = CategoryFactory(title="Livros", slug="livros")
        product = ProductFactory(category=[category])

        serializer = ProductSerializer(product)

        self.assertEqual(
            set(serializer.data.keys()),
            {"title", "description", "price", "active", "category"},
        )
        self.assertEqual(serializer.data["title"], product.title)
        self.assertEqual(serializer.data["price"], product.price)
        self.assertEqual(serializer.data["active"], product.active)
        self.assertEqual(len(serializer.data["category"]), 1)
        self.assertEqual(serializer.data["category"][0]["title"], "Livros")

    def test_product_serializer_requires_title_and_category(self):
        data_without_title = self.valid_data.copy()
        data_without_title.pop("title")
        serializer = ProductSerializer(data=data_without_title)
        self.assertFalse(serializer.is_valid())
        self.assertIn("title", serializer.errors)

        data_without_category = self.valid_data.copy()
        data_without_category["category"] = []
        serializer_cat = ProductSerializer(data=data_without_category)
        self.assertFalse(serializer_cat.is_valid())
        self.assertIn("category", serializer_cat.errors)

    def test_product_serializer_rejects_negative_price(self):
        invalid_data = self.valid_data.copy()
        invalid_data["price"] = -10

        serializer = ProductSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("price", serializer.errors)