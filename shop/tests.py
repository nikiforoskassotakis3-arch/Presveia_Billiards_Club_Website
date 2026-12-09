from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Item, Order, Rating


class PresveiaTests(TestCase):

    def setUp(self):
        # The test database starts empty, so each test gets its own small data set
        self.category = Category.objects.create(name="Cues", slug="cues")
        self.item = Item.objects.create(
            category=self.category, name="Poison VX Break Cue", slug="poison-vx-break-cue",
            brand="Poison", price="379.00",
        )
        self.alice = User.objects.create_user("alice", "alice@example.com", "test-pass-123")
        self.bob = User.objects.create_user("bob", "bob@example.com", "test-pass-123")
        self.alice_order = Order.objects.create(user=self.alice, total="379.00")

    def test_search_finds_item(self):
        response = self.client.get(reverse("search"), {"q": "vx"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Poison VX Break Cue")

    def test_orders_need_login(self):
        response = self.client.get(reverse("order_list"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('order_list')}")

    def test_normal_user_cannot_open_management(self):
        self.client.force_login(self.bob)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_cannot_open_someone_elses_order(self):
        self.client.force_login(self.bob)
        response = self.client.get(reverse("order_detail", args=[self.alice_order.id]))
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")

    def test_rating_outside_1_to_5_is_refused(self):
        self.client.force_login(self.alice)
        response = self.client.post(reverse("rate_item", args=[self.item.id]), {"score": 9})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Rating.objects.exists())