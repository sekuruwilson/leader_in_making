from django.contrib import admin as default_admin
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from .models import SiteSettings, ContactMessage
from .admin_site import leader_admin_site


class SiteSettingsAdmin(default_admin.ModelAdmin):
    fieldsets = (
        (_("Author Bio & Photo"), {
            'fields': ('author_name', 'author_photo', 'author_bio_en', 'author_bio_fr')
        }),
        (_("Leadership Pillars"), {
            'fields': (
                'pillars_title_en', 'pillars_title_fr',
                'pillar_1_title_en', 'pillar_1_title_fr', 'pillar_1_desc_en', 'pillar_1_desc_fr',
                'pillar_2_title_en', 'pillar_2_title_fr', 'pillar_2_desc_en', 'pillar_2_desc_fr',
                'pillar_3_title_en', 'pillar_3_title_fr', 'pillar_3_desc_en', 'pillar_3_desc_fr'
            )
        }),
        (_("Homepage Trust Indicators"), {
            'fields': (
                'trust_line_1_en', 'trust_line_1_fr',
                'trust_line_2_en', 'trust_line_2_fr',
                'trust_line_3_en', 'trust_line_3_fr'
            )
        }),
        (_("Social & Contact Settings"), {
            'fields': ('social_facebook', 'social_instagram', 'social_linkedin', 'global_whatsapp_link')
        }),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = SiteSettings.get_solo()
        return redirect(reverse('admin:core_sitesettings_change', args=[obj.pk]))


class ContactMessageAdmin(default_admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at', 'is_read')
    list_filter = ('is_read', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('name', 'email', 'subject', 'message', 'created_at')
    date_hierarchy = 'created_at'
    actions = ['mark_as_read', 'mark_as_unread']

    def mark_as_read(self, request, queryset):
        rows_updated = queryset.update(is_read=True)
        self.message_user(request, _(f"{rows_updated} messages were marked as read."))
    mark_as_read.short_description = _("Mark selected messages as read")

    def mark_as_unread(self, request, queryset):
        rows_updated = queryset.update(is_read=False)
        self.message_user(request, _(f"{rows_updated} messages were marked as unread."))
    mark_as_unread.short_description = _("Mark selected messages as unread")

    def has_add_permission(self, request):
        return False


leader_admin_site.register(SiteSettings, SiteSettingsAdmin)
leader_admin_site.register(ContactMessage, ContactMessageAdmin)
