from django.test import TestCase, override_settings
from django.urls import reverse

from .services.astrae_score_service import compute_astrae_scores, get_comparison_highlights


class ComparisonTests(TestCase):
    def test_empty(self):
        self.assertEqual(compute_astrae_scores([]), [])
        self.assertEqual(get_comparison_highlights([]), {})

    def test_score_explains_the_new_result(self):
        offers = [
            dict(platform="A", final_price=250, rating=4, eta_mins=30, astrae_score=99),
            dict(platform="B", final_price=200, rating=5, eta_mins=20, coupon_code="SAVE"),
        ]
        ranked = compute_astrae_scores(offers)
        self.assertEqual(get_comparison_highlights(ranked)["best_overall"], "B")
        self.assertEqual(ranked[0]["score_breakdown"]["coupon"], 100)
        self.assertTrue(any("High ASTRAE" in line for line in ranked[0]["score_reasons"]))
        self.assertFalse(any("High ASTRAE" in line for line in ranked[1]["score_reasons"]))
        self.assertNotIn("astrae_score", offers[1])

    @override_settings(ASTRAE_DEMO_MODE=True)
    def test_demo_registration_and_login(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        credentials = dict(username="sample", password="Example-Test-Only-42")
        response = self.client.post(reverse("user_registration"), {
            **credentials, "first_name": "Local", "last_name": "Tester",
            "email": "sample@example.invalid", "confirm_password": credentials["password"],
        })
        self.assertRedirects(response, reverse("loginn"))
        response = self.client.post(reverse("user_login"), credentials)
        self.assertRedirects(response, reverse("userhome"))
        self.assertIn("_auth_user_id", self.client.session)
        self.client.get(reverse("user_logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_health_checks_migrated_tables(self):
        self.assertEqual(self.client.get("/api/health").status_code, 200)


class WishlistAlertTests(TestCase):
    def test_entered_target_overrides_default_discount(self):
        from decimal import Decimal
        from django.contrib.auth.models import User
        from .models import PriceAlert, WishlistItem

        user = User.objects.create_user(username="alert-test")
        self.client.force_login(user)
        for submitted, expected in [("195.25", "195.25"), ("", "270.00")]:
            with self.subTest(submitted=submitted):
                item = WishlistItem.objects.create(
                    user=user, title="Headphones", current_price=Decimal("300.00"),
                )
                response = self.client.post(
                    reverse("wishlist_create_alert", args=[item.pk]),
                    {"target_price": submitted},
                )
                self.assertRedirects(response, reverse("userwishlist"), fetch_redirect_response=False)
                alert = PriceAlert.objects.get(user=user, wishlist_item=item)
                self.assertEqual(alert.target_price, Decimal(expected))

    def test_alert_without_optional_current_price(self):
        from decimal import Decimal
        from django.contrib.auth.models import User
        from .models import PriceAlert

        user = User.objects.create_user(username="price-test")
        self.client.force_login(user)
        response = self.client.post(reverse("create_price_alert"), {
            "title": "Headphones", "current_price": "", "target_price": "100.00",
        })
        self.assertRedirects(response, reverse("useralerts"), fetch_redirect_response=False)
        alert = PriceAlert.objects.get(user=user)
        self.assertEqual(alert.target_price, Decimal("100.00"))
        self.assertEqual(alert.current_price, Decimal("110.00"))
