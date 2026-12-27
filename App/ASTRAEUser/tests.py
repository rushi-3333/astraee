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
