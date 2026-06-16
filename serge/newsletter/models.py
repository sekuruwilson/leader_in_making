import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _


class Campaign(models.Model):
    STATUS_DRAFT = 'draft'
    STATUS_SENT = 'sent'

    STATUS_CHOICES = [
        (STATUS_DRAFT, _("Draft")),
        (STATUS_SENT, _("Sent")),
    ]

    subject_en = models.CharField(max_length=255, verbose_name=_("Subject (English)"))
    subject_fr = models.CharField(max_length=255, verbose_name=_("Subject (French)"), blank=True)
    body_en = models.TextField(verbose_name=_("Body (English)"))
    body_fr = models.TextField(verbose_name=_("Body (French)"), blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    recipient_count = models.PositiveIntegerField(default=0, editable=False)
    sent_at = models.DateTimeField(null=True, blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _("Campaign")
        verbose_name_plural = _("Campaigns")

    def __str__(self):
        return f"{self.subject_en} ({self.get_status_display()})"


class Subscriber(models.Model):
    email = models.EmailField(unique=True, verbose_name=_("Email Address"))
    is_verified = models.BooleanField(default=False, verbose_name=_("Is Verified"))
    verification_token = models.UUIDField(default=uuid.uuid4, editable=False, verbose_name=_("Verification Token"))
    subscribed_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Subscribed At"))

    class Meta:
        ordering = ['-subscribed_at']

    def __str__(self):
        return f"{self.email} ({'Verified' if self.is_verified else 'Pending'})"
