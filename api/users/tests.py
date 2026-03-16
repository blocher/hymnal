import json
from urllib.parse import parse_qs, urlparse

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import Client, TestCase, override_settings

User = get_user_model()


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class UserApiTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email="person@example.com", password="old-secret"
        )

    def test_password_reset_request_and_confirm(self):
        request_response = self.client.post(
            "/api/users/password-reset/request",
            json.dumps({"email": self.user.email}),
            content_type="application/json",
        )
        self.assertEqual(request_response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0].body.strip()
        reset_url = message.split("here: ", 1)[1]
        parsed = urlparse(reset_url)
        query = parse_qs(parsed.query)

        confirm_response = self.client.post(
            "/api/users/password-reset/confirm",
            json.dumps(
                {
                    "uid": query["uid"][0],
                    "token": query["token"][0],
                    "new_password": "new-secret",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(confirm_response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("new-secret"))
