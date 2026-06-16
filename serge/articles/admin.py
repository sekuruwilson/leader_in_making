from django.contrib import admin as default_admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from .models import Article
from core.admin_site import leader_admin_site


class ArticleAdmin(default_admin.ModelAdmin):
    list_display = ('title_en', 'published_date', 'status_badge')
    list_filter = ('is_published', 'published_date')
    search_fields = ('title_en', 'title_fr', 'content_en', 'content_fr', 'excerpt_en', 'excerpt_fr')
    prepopulated_fields = {'slug': ('title_en',)}
    date_hierarchy = 'published_date'
    actions = ['publish_articles', 'unpublish_articles']

    fieldsets = (
        (_("Article Identity"), {
            'fields': ('title_en', 'title_fr', 'slug', 'featured_image')
        }),
        (_("Content (English)"), {
            'fields': ('excerpt_en', 'content_en', 'meta_description_en')
        }),
        (_("Content (French)"), {
            'fields': ('excerpt_fr', 'content_fr', 'meta_description_fr')
        }),
        (_("Publication"), {
            'fields': ('is_published',)
        }),
    )

    @default_admin.display(description=_("Status"))
    def status_badge(self, obj):
        if obj.is_published:
            return format_html('<span style="color:#10B981;font-weight:600">{}</span>', 'Published')
        return format_html('<span style="color:#94A3B8;">{}</span>', 'Draft')

    def publish_articles(self, request, queryset):
        updated = queryset.update(is_published=True)
        self.message_user(request, _(f"{updated} article(s) published."))
    publish_articles.short_description = _("Publish selected articles")

    def unpublish_articles(self, request, queryset):
        updated = queryset.update(is_published=False)
        self.message_user(request, _(f"{updated} article(s) unpublished (hidden from site)."))
    unpublish_articles.short_description = _("Unpublish selected articles (hide from site)")


leader_admin_site.register(Article, ArticleAdmin)
