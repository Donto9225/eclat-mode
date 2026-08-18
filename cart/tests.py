from django.test import TestCase
from django.urls import reverse
from products.models import Category, Product


class CartTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Vêtements")
        self.product = Product.objects.create(
            name="T-shirt test",
            description="Un t-shirt",
            price=5000,
            stock=10,
            category=self.category
        )

    def test_add_to_cart(self):
        response = self.client.post(
            reverse('cart_add', args=[self.product.id]),
            {'quantity': 2}
        )
        self.assertEqual(response.status_code, 302)  # redirection après ajout

        response = self.client.get(reverse('cart_detail'))
        self.assertContains(response, "T-shirt test")
        self.assertContains(response, "10000")  # 5000 x 2

    def test_empty_cart_shows_message(self):
        response = self.client.get(reverse('cart_detail'))
        self.assertContains(response, "vide")