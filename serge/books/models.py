import uuid
from datetime import timedelta
from django.db import models
from django.utils import timezone
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _

class Book(models.Model):
    title_en = models.CharField(max_length=255, verbose_name=_("Title (English)"))
    title_fr = models.CharField(max_length=255, verbose_name=_("Title (French)"), blank=True, null=True)
    slug = models.SlugField(unique=True, help_text=_("URL slug (e.g. leader-in-the-making)"))
    
    subtitle_en = models.CharField(max_length=255, verbose_name=_("Subtitle (English)"), blank=True, null=True)
    subtitle_fr = models.CharField(max_length=255, verbose_name=_("Subtitle (French)"), blank=True, null=True)
    
    description_en = models.TextField(verbose_name=_("Description (English)"))
    description_fr = models.TextField(verbose_name=_("Description (French)"), blank=True, null=True)
    
    cover_image = models.ImageField(upload_to='books/covers/', blank=True, null=True)
    book_file = models.FileField(upload_to='books/files/', blank=True, null=True, verbose_name=_("Digital Book File (PDF)"), help_text=_("PDF that buyers will download after purchase"))
    price = models.DecimalField(max_digits=6, decimal_places=2, default=25.00, verbose_name=_("Price (USD)"))
    whatsapp_link = models.URLField(verbose_name=_("WhatsApp Order Link"), help_text=_("Link to buy the book via WhatsApp"))
    
    # What you will learn - input one point per line
    learn_points_en = models.TextField(verbose_name=_("What reader learns (English)"), help_text=_("Enter one key benefit per line"))
    learn_points_fr = models.TextField(verbose_name=_("What reader learns (French)"), blank=True, null=True, help_text=_("Enter one key benefit per line"))
    
    # Who is this book for - input one profile per line
    who_is_it_for_en = models.TextField(verbose_name=_("Who this book is for (English)"), help_text=_("Enter one target reader per line"), blank=True, null=True)
    who_is_it_for_fr = models.TextField(verbose_name=_("Who this book is for (French)"), blank=True, null=True, help_text=_("Enter one target reader per line"))
    
    # Table of contents / chapters - input one chapter per line
    table_of_contents_en = models.TextField(verbose_name=_("Table of Contents (English)"), help_text=_("Enter one chapter per line"), blank=True, null=True)
    table_of_contents_fr = models.TextField(verbose_name=_("Table of Contents (French)"), blank=True, null=True, help_text=_("Enter one chapter per line"))
    
    is_published = models.BooleanField(default=True, verbose_name=_("Is Published"))
    is_featured = models.BooleanField(default=False, verbose_name=_("Is Featured (Homepage Book)"))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title_en

    # Fallback Properties
    @property
    def title(self):
        lang = get_language()
        if lang == 'fr' and self.title_fr:
            return self.title_fr
        return self.title_en

    @property
    def subtitle(self):
        lang = get_language()
        if lang == 'fr' and self.subtitle_fr:
            return self.subtitle_fr
        return self.subtitle_en

    @property
    def description(self):
        lang = get_language()
        if lang == 'fr' and self.description_fr:
            return self.description_fr
        return self.description_en

    @property
    def learn_points_list(self):
        points = self.learn_points_fr if (get_language() == 'fr' and self.learn_points_fr) else self.learn_points_en
        if not points:
            return []
        return [p.strip() for p in points.split('\n') if p.strip()]

    @property
    def who_is_it_for_list(self):
        profiles = self.who_is_it_for_fr if (get_language() == 'fr' and self.who_is_it_for_fr) else self.who_is_it_for_en
        if not profiles:
            return []
        return [p.strip() for p in profiles.split('\n') if p.strip()]

    @property
    def table_of_contents_list(self):
        chapters = self.table_of_contents_fr if (get_language() == 'fr' and self.table_of_contents_fr) else self.table_of_contents_en
        if not chapters:
            return []
        return [c.strip() for c in chapters.split('\n') if c.strip()]


class Order(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_DELIVERED = 'delivered'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING, _("Pending")),
        (STATUS_CONFIRMED, _("Confirmed")),
        (STATUS_DELIVERED, _("Delivered")),
        (STATUS_CANCELLED, _("Cancelled")),
    ]

    book = models.ForeignKey(Book, on_delete=models.SET_NULL, null=True, related_name='orders', verbose_name=_("Book"))
    customer_name = models.CharField(max_length=150, verbose_name=_("Customer Name"))
    customer_email = models.EmailField(blank=True, verbose_name=_("Customer Email"))
    customer_phone = models.CharField(max_length=50, blank=True, verbose_name=_("Customer Phone"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, verbose_name=_("Status"))
    notes = models.TextField(blank=True, verbose_name=_("Notes"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _("Order")
        verbose_name_plural = _("Orders")

    def __str__(self):
        return f"Order #{self.pk} – {self.customer_name}"


class Testimonial(models.Model):
    book = models.ForeignKey(Book, on_delete=models.SET_NULL, blank=True, null=True, related_name='testimonials')
    reviewer_name = models.CharField(max_length=150)
    reviewer_role = models.CharField(max_length=150, help_text=_("e.g. Entrepreneur, Lead Developer"))
    reviewer_city = models.CharField(max_length=150, help_text=_("e.g. Kigali, Rwanda"))
    
    content_en = models.TextField(verbose_name=_("Review (English)"))
    content_fr = models.TextField(verbose_name=_("Review (French)"), blank=True, null=True)
    
    is_featured = models.BooleanField(default=True, verbose_name=_("Is Featured on Homepage"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Review by {self.reviewer_name}"

    @property
    def content(self):
        lang = get_language()
        if lang == 'fr' and self.content_fr:
            return self.content_fr
        return self.content_en


class PurchaseRecord(models.Model):
    """Tracks a confirmed book purchase, keyed by buyer email. Enables secure access link re-delivery."""

    email = models.EmailField(db_index=True, verbose_name=_("Buyer Email"))
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='purchases', verbose_name=_("Book"))
    access_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, verbose_name=_("Access Token"))
    token_expires_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Token Expires At"))
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"), help_text=_("Deactivate to revoke access"))
    notes = models.TextField(blank=True, verbose_name=_("Notes"), help_text=_("Internal notes e.g. payment ref"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _("Purchase Record")
        verbose_name_plural = _("Purchase Records")

    def __str__(self):
        return f"{self.email} — {self.book.title_en}"

    def refresh_token(self, hours=48):
        self.access_token = uuid.uuid4()
        self.token_expires_at = timezone.now() + timedelta(hours=hours)
        self.save(update_fields=['access_token', 'token_expires_at'])

    @property
    def is_token_valid(self):
        return bool(self.token_expires_at and timezone.now() < self.token_expires_at)


class CheckoutSession(models.Model):
    STATUS_PENDING   = 'pending'
    STATUS_PAID      = 'paid'
    STATUS_FAILED    = 'failed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (STATUS_PENDING,   _("Pending")),
        (STATUS_PAID,      _("Paid")),
        (STATUS_FAILED,    _("Failed")),
        (STATUS_CANCELLED, _("Cancelled")),
    ]

    session_id        = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    book              = models.ForeignKey(Book, on_delete=models.SET_NULL, null=True, related_name='checkout_sessions', verbose_name=_("Book"))
    buyer_name        = models.CharField(max_length=150, verbose_name=_("Buyer Name"))
    buyer_email       = models.EmailField(verbose_name=_("Buyer Email"))
    amount            = models.DecimalField(max_digits=8, decimal_places=2, verbose_name=_("Amount"))
    currency          = models.CharField(max_length=3, default='USD', verbose_name=_("Currency"))
    status            = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, verbose_name=_("Status"))
    flywire_payment_id = models.CharField(max_length=255, blank=True, verbose_name=_("Flywire Payment ID"))
    created_at        = models.DateTimeField(auto_now_add=True)
    updated_at        = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _("Checkout Session")
        verbose_name_plural = _("Checkout Sessions")

    def __str__(self):
        return f"Session {str(self.session_id)[:8]} — {self.buyer_email} — {self.status}"
