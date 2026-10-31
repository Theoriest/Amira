"""
Secure tips & investigation leads.

Privacy by design: this model deliberately does NOT store the submitter's IP
address, user-agent, or any device fingerprint. A source can submit completely
anonymously. The only identifier is a random reference code, shown once, that
the submitter can use to track the status of their tip without an account.
"""

import secrets
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


def generate_reference_code():
    """Human-friendly, unguessable tracking code, e.g. AMR-7F3K-9QX2."""
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no ambiguous 0/O/1/I
    block = lambda: "".join(secrets.choice(alphabet) for _ in range(4))
    return f"AMR-{block()}-{block()}"


def validate_attachment(f):
    """Guard uploads by size and extension using project settings."""
    max_size = getattr(settings, "MAX_UPLOAD_SIZE", 52428800)
    allowed = getattr(settings, "ALLOWED_FILE_TYPES", ["pdf", "jpg", "jpeg", "png", "txt"])
    if f.size > max_size:
        raise ValidationError(f"File is larger than the {max_size // (1024 * 1024)}MB limit.")
    ext = f.name.rsplit(".", 1)[-1].lower() if "." in f.name else ""
    if ext not in allowed:
        raise ValidationError(f"Unsupported file type '.{ext}'. Allowed: {', '.join(allowed)}.")


class Tip(models.Model):
    """A confidential tip or investigation lead from a reader or source."""

    CATEGORY_CHOICES = (
        ("corruption", "Corruption & accountability"),
        ("human_rights", "Human rights"),
        ("politics", "Politics & governance"),
        ("environment", "Environment & climate"),
        ("business", "Business & finance"),
        ("justice", "Justice & policing"),
        ("community", "Community & local"),
        ("other", "Something else"),
    )

    URGENCY_CHOICES = (
        ("routine", "No rush"),
        ("timely", "Timely — weeks matter"),
        ("urgent", "Urgent — someone is at risk"),
    )

    CONTACT_CHOICES = (
        ("none", "Do not contact me — stay anonymous"),
        ("email", "Email"),
        ("signal", "Signal"),
        ("proton", "Proton Mail"),
        ("other", "Other (I'll describe it)"),
    )

    STATUS_CHOICES = (
        ("received", "Received"),
        ("reviewing", "Under review"),
        ("investigating", "Investigating"),
        ("published", "Led to a story"),
        ("archived", "Archived"),
        ("closed", "Closed — couldn't pursue"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reference_code = models.CharField(
        max_length=20, unique=True, default=generate_reference_code, editable=False,
        help_text="Shown to the submitter once, for tracking.",
    )

    subject = models.CharField(max_length=160, help_text="One line that sums it up.")
    message = models.TextField(help_text="What happened, who's involved, how you know.")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    urgency = models.CharField(max_length=10, choices=URGENCY_CHOICES, default="routine")

    is_anonymous = models.BooleanField(default=True)
    contact_method = models.CharField(max_length=10, choices=CONTACT_CHOICES, default="none")
    contact_detail = models.CharField(
        max_length=255, blank=True, default="",
        help_text="Only filled if the source chose to share a way to reach them.",
    )

    attachment = models.FileField(
        upload_to="tips/%Y/%m/", null=True, blank=True, validators=[validate_attachment],
        help_text="Optional supporting document.",
    )

    # Newsroom-side fields (never shown to the public)
    status = models.CharField(max_length=14, choices=STATUS_CHOICES, default="received")
    status_note = models.TextField(
        blank=True, default="",
        help_text="A safe, public-facing note the submitter sees when tracking their tip.",
    )
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="handled_tips",
    )
    related_article = models.ForeignKey(
        "Articles.Article", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="source_tips",
        help_text="If this tip led to a published story, link it here.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["urgency"]),
            models.Index(fields=["-created_at"]),
        ]

    def __str__(self):
        return f"{self.reference_code} — {self.subject[:40]}"

    @property
    def public_status_label(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)
