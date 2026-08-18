from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Product
from .models import Order


class OrderSecurityTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='client1', password='testpass123')
        self.user2 = User.objects.create_user(username='client2', password='testpass123')

        self.order = Order.objects.create(
            user=self.user1,
            full_name="Client Un",
            email="client1@test.com",
            address="Adresse test",
            city="Lomé",
        )

    def test_checkout_requires_login(self):
        response = self.client.get(reverse('checkout'))
        self.assertEqual(response.status_code, 302)  # redirigé vers login

    def test_user_cannot_see_another_users_order(self):
        self.client.login(username='client2', password='testpass123')
        response = self.client.get(reverse('order_success', args=[self.order.id]))
        self.assertEqual(response.status_code, 404)  # pas trouvé, car appartient à user1

    def test_owner_can_see_their_order(self):
        self.client.login(username='client1', password='testpass123')
        response = self.client.get(reverse('order_success', args=[self.order.id]))
        self.assertEqual(response.status_code, 200)