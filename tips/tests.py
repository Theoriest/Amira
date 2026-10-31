"""
Tests for the confidential tips channel.

These guard the privacy guarantees the product makes — especially that a tip can
be submitted anonymously, with no account, and that no network identifiers are stored.
"""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from tips.models import Tip, generate_reference_code

User = get_user_model()


class TipModelTests(TestCase):
    def test_reference_code_is_unique_and_formatted(self):
        codes = {generate_reference_code() for _ in range(200)}
        self.assertEqual(len(codes), 200)  # effectively no collisions
        self.assertTrue(all(c.startswith("AMR-") and len(c) == 13 for c in codes))

    def test_model_stores_no_network_identifiers(self):
        """Privacy by design: the model must not carry IP/user-agent fields."""
        field_names = {f.name for f in Tip._meta.get_fields()}
        for forbidden in ("ip_address", "ip", "user_agent", "device", "fingerprint"):
            self.assertNotIn(forbidden, field_names)


class TipSubmissionTests(TestCase):
    def test_anonymous_submission_without_account(self):
        resp = self.client.post(reverse("tips:submit_tip"), {
            "subject": "Public funds missing",
            "message": "Here is what I saw and how I know it, in enough detail to act on.",
            "category": "solution", "urgency": "timely",
            "contact_method": "none", "contact_detail": "", "confirm": "on",
        }, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Tip.objects.count(), 1)
        tip = Tip.objects.first()
        self.assertTrue(tip.is_anonymous)
        self.assertEqual(tip.contact_detail, "")
        self.assertContains(resp, tip.reference_code)

    def test_contact_method_requires_detail(self):
        resp = self.client.post(reverse("tips:submit_tip"), {
            "subject": "s", "message": "a long enough message body here",
            "category": "other", "urgency": "routine",
            "contact_method": "signal", "contact_detail": "", "confirm": "on",
        })
        self.assertEqual(resp.status_code, 200)  # re-rendered with errors
        self.assertEqual(Tip.objects.count(), 0)

    def test_tracking_by_reference_code(self):
        tip = Tip.objects.create(subject="s", message="m", status="investigating",
                                 status_note="Actively investigating now.")
        resp = self.client.post(reverse("tips:check_status"), {"reference_code": tip.reference_code})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Actively investigating now.")

    def test_tracking_unknown_code(self):
        resp = self.client.post(reverse("tips:check_status"), {"reference_code": "AMR-XXXX-XXXX"})
        self.assertContains(resp, "No submission matches that code")


class TipInboxAccessTests(TestCase):
    def setUp(self):
        self.journalist = User.objects.create_user(
            username="j", password="p", user_role="journalist")
        self.reader = User.objects.create_user(
            username="r", password="p", user_role="reader")
        Tip.objects.create(subject="s", message="m")

    def test_inbox_requires_login(self):
        resp = self.client.get(reverse("tips:tip_inbox"))
        self.assertEqual(resp.status_code, 302)  # to login

    def test_reader_cannot_access_inbox(self):
        self.client.login(username="r", password="p")
        resp = self.client.get(reverse("tips:tip_inbox"), follow=True)
        self.assertNotContains(resp, "Story submissions")

    def test_journalist_can_access_inbox(self):
        self.client.login(username="j", password="p")
        resp = self.client.get(reverse("tips:tip_inbox"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Story submissions")
