from django.contrib import admin as default_admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from .models import Book, Order, Testimonial, PurchaseRecord, CheckoutSession
from core.admin_site import leader_admin_site


class TestimonialInline(default_admin.TabularInline):
    model = Testimonial
    extra = 1
    fields = ('reviewer_name', 'reviewer_role', 'reviewer_city', 'is_featured')


class BookAdmin(default_admin.ModelAdmin):
    list_display = ('title_en', 'price', 'is_published', 'is_featured', 'has_file', 'created_at')
    list_filter = ('is_published', 'is_featured', 'created_at')
    search_fields = ('title_en', 'title_fr', 'subtitle_en', 'subtitle_fr', 'description_en', 'description_fr')
    prepopulated_fields = {'slug': ('title_en',)}
    inlines = [TestimonialInline]
    actions = ['publish_books', 'unpublish_books']

    fieldsets = (
        (_("Basic Information"), {
            'fields': ('title_en', 'title_fr', 'slug', 'subtitle_en', 'subtitle_fr',
                       'cover_image', 'price', 'whatsapp_link')
        }),
        (_("Book Content (English)"), {
            'fields': ('description_en', 'learn_points_en', 'who_is_it_for_en', 'table_of_contents_en')
        }),
        (_("Book Content (French)"), {
            'fields': ('description_fr', 'learn_points_fr', 'who_is_it_for_fr', 'table_of_contents_fr')
        }),
        (_("Digital Delivery"), {
            'fields': ('book_file',),
            'description': _("Upload the PDF that buyers will download after purchase."),
        }),
        (_("Publication Settings"), {
            'fields': ('is_published', 'is_featured')
        }),
    )

    @default_admin.display(description=_("Digital File"), boolean=False)
    def has_file(self, obj):
        if obj.book_file:
            return format_html('<span style="color:#10B981;font-weight:600">{}</span>', 'Yes')
        return format_html('<span style="color:#94A3B8;">{}</span>', '—')

    def publish_books(self, request, queryset):
        updated = queryset.update(is_published=True)
        self.message_user(request, _(f"{updated} book(s) published."))
    publish_books.short_description = _("Publish selected books")

    def unpublish_books(self, request, queryset):
        updated = queryset.update(is_published=False)
        self.message_user(request, _(f"{updated} book(s) unpublished."))
    unpublish_books.short_description = _("Unpublish selected books (hide from site)")


class OrderAdmin(default_admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'customer_email', 'customer_phone', 'book', 'status', 'created_at')
    list_filter = ('status', 'book', 'created_at')
    search_fields = ('customer_name', 'customer_email', 'customer_phone', 'notes')
    date_hierarchy = 'created_at'
    list_editable = ('status',)
    actions = ['mark_confirmed', 'mark_delivered', 'mark_cancelled']

    fieldsets = (
        (_("Customer"), {'fields': ('customer_name', 'customer_email', 'customer_phone')}),
        (_("Order Details"), {'fields': ('book', 'status', 'notes')}),
    )

    def mark_confirmed(self, request, queryset):
        updated = queryset.update(status=Order.STATUS_CONFIRMED)
        self.message_user(request, _(f"{updated} orders marked as confirmed."))
    mark_confirmed.short_description = _("Mark as Confirmed")

    def mark_delivered(self, request, queryset):
        updated = queryset.update(status=Order.STATUS_DELIVERED)
        self.message_user(request, _(f"{updated} orders marked as delivered."))
    mark_delivered.short_description = _("Mark as Delivered")

    def mark_cancelled(self, request, queryset):
        updated = queryset.update(status=Order.STATUS_CANCELLED)
        self.message_user(request, _(f"{updated} orders marked as cancelled."))
    mark_cancelled.short_description = _("Mark as Cancelled")


class TestimonialAdmin(default_admin.ModelAdmin):
    list_display = ('reviewer_name', 'reviewer_role', 'reviewer_city', 'book', 'is_featured')
    list_filter = ('is_featured', 'book', 'created_at')
    search_fields = ('reviewer_name', 'reviewer_role', 'reviewer_city', 'content_en', 'content_fr')
    raw_id_fields = ('book',)
    actions = ['feature_testimonials', 'unfeature_testimonials']

    fieldsets = (
        (_("Reviewer"), {'fields': ('reviewer_name', 'reviewer_role', 'reviewer_city', 'book', 'is_featured')}),
        (_("Content (English)"), {'fields': ('content_en',)}),
        (_("Content (French)"), {'fields': ('content_fr',)}),
    )

    def feature_testimonials(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, _(f"{updated} testimonial(s) featured on homepage."))
    feature_testimonials.short_description = _("Feature on homepage")

    def unfeature_testimonials(self, request, queryset):
        updated = queryset.update(is_featured=False)
        self.message_user(request, _(f"{updated} testimonial(s) removed from homepage."))
    unfeature_testimonials.short_description = _("Remove from homepage")


class PurchaseRecordAdmin(default_admin.ModelAdmin):
    list_display = ('email', 'book', 'is_active', 'token_status', 'created_at', 'resend_link')
    list_filter = ('is_active', 'book', 'created_at')
    search_fields = ('email', 'notes', 'book__title_en')
    readonly_fields = ('access_token', 'token_expires_at', 'created_at')
    date_hierarchy = 'created_at'
    list_editable = ('is_active',)
    actions = ['resend_access_email', 'revoke_access']

    fieldsets = (
        (_("Buyer"), {'fields': ('email', 'book', 'is_active', 'notes')}),
        (_("Access Token"), {
            'fields': ('access_token', 'token_expires_at'),
            'classes': ('collapse',),
        }),
        (_("Timestamps"), {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )

    @default_admin.display(description=_("Link Status"))
    def token_status(self, obj):
        if not obj.token_expires_at:
            return format_html('<span style="color:#888">{}</span>', 'No link sent')
        if obj.is_token_valid:
            return format_html('<span style="color:#10B981;font-weight:600">{}</span>', 'Valid')
        return format_html('<span style="color:#F43F5E">{}</span>', 'Expired')

    @default_admin.display(description="")
    def resend_link(self, obj):
        return format_html(
            '<a href="../resend/{}/email/" style="color:#6366F1;font-weight:600">Resend</a>',
            obj.pk,
        )

    def resend_access_email(self, request, queryset):
        from django.core.mail import EmailMultiAlternatives
        from django.template.loader import render_to_string
        from django.conf import settings
        count = 0
        for record in queryset.filter(is_active=True).select_related('book'):
            record.refresh_token(hours=48)
            access_url = request.build_absolute_uri(f"/en/books/access/{record.access_token}/")
            context = {
                'record': record, 'book': record.book,
                'access_url': access_url, 'author_name': 'Serges Niyondiko',
            }
            subject = f"Your access to {record.book.title_en}"
            text_body = render_to_string('books/emails/access_link.txt', context)
            html_body = render_to_string('books/emails/access_link.html', context)
            msg = EmailMultiAlternatives(subject, text_body, settings.DEFAULT_FROM_EMAIL, [record.email])
            msg.attach_alternative(html_body, "text/html")
            msg.send(fail_silently=True)
            count += 1
        self.message_user(request, _(f"Access email sent to {count} buyer(s)."))
    resend_access_email.short_description = _("Resend access link to selected buyers")

    def revoke_access(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f"{updated} buyer(s) access revoked."))
    revoke_access.short_description = _("Revoke access for selected buyers")


class CheckoutSessionAdmin(default_admin.ModelAdmin):
    list_display = ('short_id', 'buyer_name', 'buyer_email', 'book', 'amount', 'currency', 'status', 'created_at')
    list_filter = ('status', 'currency', 'book', 'created_at')
    search_fields = ('buyer_name', 'buyer_email', 'flywire_payment_id')
    readonly_fields = ('session_id', 'flywire_payment_id', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'

    @default_admin.display(description=_("Session ID"))
    def short_id(self, obj):
        return str(obj.session_id)[:8] + '…'


leader_admin_site.register(Book, BookAdmin)
leader_admin_site.register(Order, OrderAdmin)
leader_admin_site.register(Testimonial, TestimonialAdmin)
leader_admin_site.register(PurchaseRecord, PurchaseRecordAdmin)
leader_admin_site.register(CheckoutSession, CheckoutSessionAdmin)
