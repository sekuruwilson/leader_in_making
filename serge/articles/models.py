from django.db import models
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _

class Article(models.Model):
    title_en = models.CharField(max_length=255, verbose_name=_("Title (English)"))
    title_fr = models.CharField(max_length=255, verbose_name=_("Title (French)"), blank=True, null=True)
    slug = models.SlugField(unique=True, help_text=_("URL slug (e.g. leadership-in-the-making)"))
    
    content_en = models.TextField(verbose_name=_("Content (English)"), help_text=_("HTML content for the article"))
    content_fr = models.TextField(verbose_name=_("Content (French)"), blank=True, null=True, help_text=_("HTML content for the article"))
    
    excerpt_en = models.TextField(verbose_name=_("Excerpt (English)"), help_text=_("Short summary for preview pages"))
    excerpt_fr = models.TextField(verbose_name=_("Excerpt (French)"), blank=True, null=True, help_text=_("Short summary for preview pages"))
    
    featured_image = models.ImageField(upload_to='articles/', blank=True, null=True)
    published_date = models.DateTimeField(verbose_name=_("Published Date"), auto_now_add=True)
    is_published = models.BooleanField(default=True, verbose_name=_("Is Published"))
    
    meta_description_en = models.CharField(max_length=160, blank=True, null=True, verbose_name=_("SEO Meta Description (English)"))
    meta_description_fr = models.CharField(max_length=160, blank=True, null=True, verbose_name=_("SEO Meta Description (French)"))

    class Meta:
        ordering = ['-published_date']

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
    def content(self):
        lang = get_language()
        if lang == 'fr' and self.content_fr:
            return self.content_fr
        return self.content_en

    @property
    def excerpt(self):
        lang = get_language()
        if lang == 'fr' and self.excerpt_fr:
            return self.excerpt_fr
        return self.excerpt_en

    @property
    def meta_description(self):
        lang = get_language()
        if lang == 'fr' and self.meta_description_fr:
            return self.meta_description_fr
        if self.meta_description_en:
            return self.meta_description_en
        return self.excerpt[:155] if self.excerpt else ""
