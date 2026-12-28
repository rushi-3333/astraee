from unittest.mock import patch

from django.test import Client, SimpleTestCase
from django.urls import reverse


class AuthFormTests(SimpleTestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)

    def test_forms_are_uncached_and_recover_from_stale_tokens(self):
        for page, action in (("loginn", "user_login"), ("register", "user_registration")):
            with self.subTest(page=page):
                response = self.client.get(reverse(page))
                self.assertIn("no-store", response["Cache-Control"])
                old = response.cookies["csrftoken"].value
                self.client.cookies.clear()
                fresh = self.client.get(reverse(page)).cookies["csrftoken"].value
                self.assertNotEqual(old, fresh)
                rejected = self.client.post(reverse(action), {
                    "csrfmiddlewaretoken": old, "password": "do-not-echo",
                })
                self.assertContains(rejected, "This form expired", status_code=403)
                self.assertContains(rejected, 'name="csrfmiddlewaretoken"', status_code=403)
                self.assertNotContains(rejected, "do-not-echo", status_code=403)
                self.assertIn("no-store", rejected["Cache-Control"])

    @patch("ASTRAE.views.authenticate", return_value=None)
    def test_current_cookie_accepted_only_for_valid_request(self, authenticate):
        token = self.client.head(reverse("loginn")).cookies["csrftoken"].value
        url = reverse("user_login")
        data = {"csrfmiddlewaretoken": token}
        self.assertEqual(self.client.post(url).status_code, 403)
        self.assertEqual(self.client.post(url, data, HTTP_ORIGIN="https://other.invalid").status_code, 403)
        authenticate.assert_not_called()
        self.assertRedirects(self.client.post(url, data), reverse("loginn"), fetch_redirect_response=False)
        authenticate.assert_called_once()
