from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Message
from .services import ConsoleProvider, ProviderError, SMSProvider, SMSService, TwilioProvider, get_provider


class FailingProvider(SMSProvider):
    name = "failing"

    def send(self, to, body):
        raise ProviderError("boom")


class StrategyPatternTests(TestCase):
    def test_factory_returns_console_by_default(self):
        with self.settings():
            import os
            os.environ.pop("SMS_PROVIDER", None)
            self.assertIsInstance(get_provider(), ConsoleProvider)

    def test_factory_selects_by_env(self):
        import os
        os.environ["SMS_PROVIDER"] = "twilio"
        os.environ.update(TWILIO_ACCOUNT_SID="ACx", TWILIO_AUTH_TOKEN="t", TWILIO_FROM_NUMBER="+15005550006")
        try:
            self.assertIsInstance(get_provider(), TwilioProvider)
            os.environ["SMS_PROVIDER"] = "nope"
            with self.assertRaises(ProviderError):
                get_provider()
        finally:
            os.environ.pop("SMS_PROVIDER", None)

    def test_service_records_success_with_any_strategy(self):
        msg = SMSService(ConsoleProvider()).send_message("+639171234567", "hi")
        self.assertEqual(msg.status, Message.Status.SENT)
        self.assertEqual(msg.provider, "console")

    def test_service_records_failure_from_swapped_strategy(self):
        msg = SMSService(FailingProvider()).send_message("+639171234567", "hi")
        self.assertEqual(msg.status, Message.Status.FAILED)
        self.assertEqual(msg.error, "boom")


class ViewTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("tester", password="pw12345!")

    def test_login_required(self):
        self.assertEqual(self.client.get(reverse("send")).status_code, 302)

    def test_send_creates_record(self):
        self.client.login(username="tester", password="pw12345!")
        resp = self.client.post(reverse("send"), {"to_number": "+63 917 123 4567", "body": "Hello"})
        self.assertEqual(resp.status_code, 302)
        m = Message.objects.get()
        self.assertEqual(m.to_number, "+639171234567")

    def test_invalid_number_rejected(self):
        self.client.login(username="tester", password="pw12345!")
        resp = self.client.post(reverse("send"), {"to_number": "0917", "body": "Hello"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Message.objects.count(), 0)

    def test_history_and_delete(self):
        self.client.login(username="tester", password="pw12345!")
        m = Message.objects.create(to_number="+639171234567", body="x", provider="console", status="sent")
        self.assertContains(self.client.get(reverse("history")), "+639171234567")
        self.client.post(reverse("delete", args=[m.pk]))
        self.assertEqual(Message.objects.count(), 0)

    def test_health(self):
        resp = self.client.get(reverse("health"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["database"], "ok")
