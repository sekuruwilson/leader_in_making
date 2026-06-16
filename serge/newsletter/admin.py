import csv
from django.contrib import admin as default_admin
from django.core.mail import send_mail
from django.http import HttpResponse
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from .models import Campaign, Subscriber
from core.admin_site import leader_admin_site


class CampaignAdmin(default_admin.ModelAdmin):
    list_display = ('subject_en', 'status', 'recipient_count', 'sent_at', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('subject_en', 'subject_fr', 'body_en')
    readonly_fields = ('recipient_count', 'sent_at', 'created_at')
    actions = ['send_campaign']

    fieldsets = (
        (_("Campaign Content (English)"), {'fields': ('subject_en', 'body_en')}),
        (_("Campaign Content (French)"), {'fields': ('subject_fr', 'body_fr'), 'classes': ('collapse',)}),
        (_("Status"), {'fields': ('status', 'recipient_count', 'sent_at', 'created_at')}),
    )

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path(
                '<int:campaign_id>/send-confirm/',
                self.admin_site.admin_view(self.send_confirm_view),
                name='newsletter_campaign_send_confirm',
            ),
        ]
        return custom + urls

    def send_confirm_view(self, request, campaign_id):
        campaign = Campaign.objects.get(pk=campaign_id)
        recipients = Subscriber.objects.filter(is_verified=True)

        if request.method == 'POST':
            sent = 0
            for subscriber in recipients:
                try:
                    send_mail(
                        subject=campaign.subject_en,
                        message=campaign.body_en,
                        from_email=None,
                        recipient_list=[subscriber.email],
                        fail_silently=True,
                    )
                    sent += 1
                except Exception:
                    pass
            campaign.status = Campaign.STATUS_SENT
            campaign.recipient_count = sent
            campaign.sent_at = timezone.now()
            campaign.save()
            self.message_user(request, _(f"Campaign sent to {sent} verified subscribers."))
            return redirect(reverse('admin:newsletter_campaign_changelist'))

        context = {
            **self.admin_site.each_context(request),
            'campaign': campaign,
            'recipient_count': recipients.count(),
            'title': _("Confirm Campaign Send"),
        }
        return TemplateResponse(request, 'admin/newsletter/campaign_send_confirm.html', context)

    def send_campaign(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(request, _("Please select exactly one campaign to send."), level='error')
            return
        campaign = queryset.first()
        if campaign.status == Campaign.STATUS_SENT:
            self.message_user(request, _("This campaign has already been sent."), level='error')
            return
        return redirect(reverse('admin:newsletter_campaign_send_confirm', args=[campaign.pk]))
    send_campaign.short_description = _("Send selected campaign to all verified subscribers")


class SubscriberAdmin(default_admin.ModelAdmin):
    list_display = ('email', 'is_verified', 'subscribed_at')
    list_filter = ('is_verified', 'subscribed_at')
    search_fields = ('email',)
    date_hierarchy = 'subscribed_at'
    actions = ['export_subscribers_csv', 'mark_verified', 'mark_unverified']

    def export_subscribers_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="subscribers.csv"'
        writer = csv.writer(response)
        writer.writerow(['Email', 'Verified', 'Subscribed At'])
        for subscriber in queryset:
            writer.writerow([subscriber.email, subscriber.is_verified, subscriber.subscribed_at])
        return response
    export_subscribers_csv.short_description = _("Export selected subscribers to CSV")

    def mark_verified(self, request, queryset):
        rows_updated = queryset.update(is_verified=True)
        self.message_user(request, _(f"{rows_updated} subscribers were marked as verified."))
    mark_verified.short_description = _("Mark selected subscribers as verified")

    def mark_unverified(self, request, queryset):
        rows_updated = queryset.update(is_verified=False)
        self.message_user(request, _(f"{rows_updated} subscribers were marked as unverified."))
    mark_unverified.short_description = _("Mark selected subscribers as unverified")


leader_admin_site.register(Campaign, CampaignAdmin)
leader_admin_site.register(Subscriber, SubscriberAdmin)
