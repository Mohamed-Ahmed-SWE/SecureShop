import re
from decimal import Decimal

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from carts.models import Cart, CartItem
from orders.models import Order
from products.models import Category, Product


class ShopRegressionTests(TestCase):
    """Each test covers a finding from the December 2026 Red Team scan."""

    def setUp(self):
        self.user = User.objects.create_user("shopper", "shopper@example.com", "Disposable-Test-123!")
        self.user.profile.store_credit = Decimal("100.00")
        self.user.profile.save()
        category = Category.objects.create(name="Shop tests")
        self.product = Product.objects.create(name="Mug", category=category, price=Decimal("10.00"), stock=5)
        self.hidden = Product.objects.create(
            name="Hidden mug", category=category, price=Decimal("10.00"), stock=5, is_active=False
        )
        self.cart = Cart.objects.create(user=self.user, tax=Decimal("1.00"))
        self.item = CartItem.objects.create(cart=self.cart, product=self.product, quantity=2)
        self.client.force_login(self.user)
        self.api = APIClient()
        self.api.force_authenticate(self.user)

    def test_cart_buttons_call_the_working_url(self):
        html = self.client.get(reverse("cart_page")).content.decode()
        urls = set(re.findall(r"""fetch\(["']([^"']*update-quantity/)["']""", html))
        self.assertEqual(urls, {reverse("update-cart-quantity")})
        response = self.client.post(
            urls.pop(), {"item_id": self.item.pk, "quantity": 3}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        self.item.refresh_from_db()
        self.assertEqual(self.item.quantity, 3)

    def test_api_checkout_charges_shipping_and_tax(self):
        response = self.api.post("/api/orders/checkout/")
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.json()["amount_charged"], "26.00")
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.store_credit, Decimal("74.00"))

    def test_hidden_product_cannot_be_seen_or_bought(self):
        self.assertNotContains(self.client.get(reverse("shop")), "Hidden mug")
        self.assertEqual(self.client.post(reverse("shop"), {"product_id": self.hidden.pk}).status_code, 404)
        self.assertEqual(
            self.api.post("/api/carts/cart/add/", {"product": self.hidden.pk}, format="json").status_code, 404
        )
        CartItem.objects.create(cart=self.cart, product=self.hidden, quantity=1)
        self.assertEqual(self.api.post("/api/orders/checkout/").status_code, 400)
        self.assertEqual(
            self.client.post("/api/carts/orders/checkout/", {}, content_type="application/json").status_code, 400
        )
        self.assertFalse(Order.objects.exists())

    def test_api_signup_sends_a_working_confirmation_link(self):
        response = APIClient().post(
            "/api/users/signup/",
            {"username": "newbie", "email": "newbie@example.com", "password": "Disposable-Test-123!"},
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(len(mail.outbox), 1)
        path = re.search(r"/dashboard/confirm/\S+", mail.outbox[0].body).group()
        self.client.get(path)
        self.assertTrue(User.objects.get(username="newbie").is_active)

    def test_get_cannot_change_the_cart(self):
        self.assertEqual(self.client.get(reverse("clear_cart")).status_code, 405)
        self.assertEqual(self.client.get(reverse("remove_from_cart", args=[self.item.pk])).status_code, 405)
        self.assertEqual(self.cart.items.count(), 1)

    def test_every_sort_option_works(self):
        for sort in ("name", "price-low", "price-high", "newest", "popular"):
            self.assertEqual(self.client.get(reverse("shop"), {"sort": sort}).status_code, 200, sort)
