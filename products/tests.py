from django.test import TestCase
from .models import Category, Product


class ProductModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Vêtements")
        self.product = Product.objects.create(
            name="T-shirt test",
            description="Un t-shirt",
            price=5000,
            stock=10,
            category=self.category
        )

    def test_product_str(self):
        self.assertEqual(str(self.product), "T-shirt test")

    def test_product_list_page_status_code(self):
        response = self.client.get('/products/')
        self.assertEqual(response.status_code, 200)

    def test_product_detail_page_status_code(self):
        response = self.client.get(f'/products/{self.product.id}/')
        self.assertEqual(response.status_code, 200)

    def test_search_filters_results(self):
        Product.objects.create(
            name="Pantalon",
            description="Un pantalon",
            price=8000,
            stock=5,
            category=self.category
        )
        response = self.client.get('/products/?q=T-shirt')
        self.assertContains(response, "T-shirt test")
        self.assertNotContains(response, "Pantalon")