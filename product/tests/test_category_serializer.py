from django.test import TestCase

from product.factories import CategoryFactory
from product.models import Category
from product.serializers import CategorySerializer


class TestCategorySerializer(TestCase):
    def setUp(self):
        self.valid_data = {
            "title": "Eletrônicos",
            "slug": "eletronicos",
            "description": "Produtos eletrônicos",
            "active": True,
        }

    def test_category_serializer_accepts_valid_data(self):
        serializer = CategorySerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_category_serializer_creates_object(self):
        serializer = CategorySerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        category = serializer.save()

        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(category.title, "Eletrônicos")
        self.assertEqual(category.slug, "eletronicos")

    def test_category_serializer_returns_expected_fields(self):
        category = CategoryFactory()
        serializer = CategorySerializer(category)

        self.assertEqual(
            set(serializer.data.keys()),
            {"title", "slug", "description", "active"},
        )
        self.assertEqual(serializer.data["title"], category.title)
        self.assertEqual(serializer.data["slug"], category.slug)
        self.assertEqual(serializer.data["description"], category.description)
        self.assertEqual(serializer.data["active"], category.active)

    def test_category_serializer_requires_title(self):
        data = self.valid_data.copy()
        data.pop("title")

        serializer = CategorySerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("title", serializer.errors)

    def test_category_serializer_requires_slug(self):
        data = self.valid_data.copy()
        data.pop("slug")

        serializer = CategorySerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("slug", serializer.errors)

    def test_category_serializer_rejects_invalid_and_duplicate_slug(self):
        invalid_data = self.valid_data.copy()
        invalid_data["slug"] = "slug invalido com espacos!"
        serializer = CategorySerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("slug", serializer.errors)

        CategoryFactory(slug="eletronicos")
        duplicate_serializer = CategorySerializer(data=self.valid_data)
        self.assertFalse(duplicate_serializer.is_valid())
        self.assertIn("slug", duplicate_serializer.errors)