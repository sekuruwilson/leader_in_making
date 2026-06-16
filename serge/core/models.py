from django.db import models
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _

class SiteSettings(models.Model):
    author_name = models.CharField(max_length=200, default="Serges Niyondiko")
    author_photo = models.ImageField(upload_to='author/', blank=True, null=True)
    
    # Author Bio translation
    author_bio_en = models.TextField(verbose_name=_("Author Biography (English)"))
    author_bio_fr = models.TextField(verbose_name=_("Author Biography (French)"), blank=True, null=True)
    
    # Pillars
    pillars_title_en = models.CharField(max_length=255, default="Three Leadership Pillars")
    pillars_title_fr = models.CharField(max_length=255, default="Trois Piliers du Leadership", blank=True, null=True)
    
    pillar_1_title_en = models.CharField(max_length=255, default="Lead Yourself First")
    pillar_1_title_fr = models.CharField(max_length=255, default="Dirigez-vous D'abord", blank=True, null=True)
    pillar_1_desc_en = models.TextField(blank=True, null=True)
    pillar_1_desc_fr = models.TextField(blank=True, null=True)
    
    pillar_2_title_en = models.CharField(max_length=255, default="Discipline Over Motivation")
    pillar_2_title_fr = models.CharField(max_length=255, default="La Discipline sur la Motivation", blank=True, null=True)
    pillar_2_desc_en = models.TextField(blank=True, null=True)
    pillar_2_desc_fr = models.TextField(blank=True, null=True)
    
    pillar_3_title_en = models.CharField(max_length=255, default="Influence Through Integrity")
    pillar_3_title_fr = models.CharField(max_length=255, default="L'influence par l'Intégrité", blank=True, null=True)
    pillar_3_desc_en = models.TextField(blank=True, null=True)
    pillar_3_desc_fr = models.TextField(blank=True, null=True)
    
    # Social Links
    social_facebook = models.URLField(blank=True, null=True)
    social_instagram = models.URLField(blank=True, null=True)
    social_linkedin = models.URLField(blank=True, null=True)
    
    # Homepage trust lines (e.g. "1,000+ Readers", "Available Worldwide", "Top Rating")
    trust_line_1_en = models.CharField(max_length=100, blank=True, null=True)
    trust_line_1_fr = models.CharField(max_length=100, blank=True, null=True)
    
    trust_line_2_en = models.CharField(max_length=100, blank=True, null=True)
    trust_line_2_fr = models.CharField(max_length=100, blank=True, null=True)
    
    trust_line_3_en = models.CharField(max_length=100, blank=True, null=True)
    trust_line_3_fr = models.CharField(max_length=100, blank=True, null=True)
    
    # Default whatsapp link
    global_whatsapp_link = models.URLField(blank=True, null=True)

    class Meta:
        verbose_name = _("Site Settings")
        verbose_name_plural = _("Site Settings")

    def __str__(self):
        return self.author_name

    def save(self, *args, **kwargs):
        self.pk = 1  # Force singleton instance
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # Prevent deleting the single settings instance

    @classmethod
    def get_solo(cls):
        obj, created = cls.objects.get_or_create(
            pk=1,
            defaults={
                "author_bio_en": (
                    "Serges Niyondiko is an economist by training, specializing in Finance and Accounting. "
                    "Passionate about leadership development, training, and personal transformation, he has dedicated his life "
                    "to supporting individuals who aspire to unlock their potential and create a positive impact within their communities.\n\n"
                    "After completing his university studies, he undertook an intensive six-month professional training program in Finance, "
                    "Accounting, Auditing, and Taxation, which was validated by a certificate of competence.\n\n"
                    "Driven by a calling to serve and make an impact, he also completed a two-year missionary training program at the "
                    "International School of Mission (ISM), where he developed skills in spiritual leadership, personal guidance, and community development.\n\n"
                    "In his pursuit of strengthening his mentoring and leadership capabilities, he completed a specialized six-month training "
                    "in Leadership and Mentorship, earning a certification.\n\n"
                    "As a speaker, trainer, and coach, Serges Niyondiko addresses topics related to leadership, personal development, vision, "
                    "excellence, personal growth, and transforming potential into tangible impact.\n\n"
                    "He was born on March 23, 1980, in Gitaramuka, Mugamba, Bururi, Burundi. He is married and a father of four children."
                ),
                "author_bio_fr": (
                    "Serges Niyondiko est économiste de formation, spécialisé en Finance et Comptabilité. "
                    "Passionné par le développement du leadership, la formation et la transformation des individus, il a consacré sa vie "
                    "à l'accompagnement des personnes désireuses de révéler leur potentiel et d'exercer une influence positive dans leur communauté.\n\n"
                    "Après ses études universitaires, il a suivi une formation professionnelle intensive de six mois en Finance, "
                    "Comptabilité, Audit et Fiscalité, sanctionnée par un certificat de compétence.\n\n"
                    "Animé par une vocation de service et d'impact, il a également effectué une formation de deux ans en missionariat "
                    "à l'International School of Mission (ISM), où il a acquis des compétences en leadership spirituel, en accompagnement des personnes "
                    "et en développement communautaire.\n\n"
                    "Dans le souci de renforcer ses capacités d'encadrement et de mentorat, il a suivi une formation spécialisée de six mois "
                    "en Leadership et Mentorat, couronnée par l'obtention d'un certificat.\n\n"
                    "Conférencier, formateur et coach, Serges Niyondiko intervient sur des thématiques liées au leadership, "
                    "au développement personnel, à la vision, à l'excellence, à la croissance personnelle et à la transformation du potentiel en impact concret.\n\n"
                    "Né le 23 mars 1980, à Gitaramuka-Mugamba-Bururi au Burundi. Il est marié et père de quatre enfants."
                ),
                "trust_line_1_en": "1,000+ Readers",
                "trust_line_1_fr": "1 000+ Lecteurs",
                "trust_line_2_en": "Bilingual Edition",
                "trust_line_2_fr": "Édition Bilingue",
                "trust_line_3_en": "Rwanda & Worldwide",
                "trust_line_3_fr": "Rwanda & International",
            }
        )
        return obj

    # Fallback Properties
    @property
    def author_bio(self):
        lang = get_language()
        if lang == 'fr' and self.author_bio_fr:
            return self.author_bio_fr
        return self.author_bio_en

    @property
    def pillars_title(self):
        lang = get_language()
        if lang == 'fr' and self.pillars_title_fr:
            return self.pillars_title_fr
        return self.pillars_title_en

    @property
    def pillar_1_title(self):
        lang = get_language()
        if lang == 'fr' and self.pillar_1_title_fr:
            return self.pillar_1_title_fr
        return self.pillar_1_title_en

    @property
    def pillar_1_desc(self):
        lang = get_language()
        if lang == 'fr' and self.pillar_1_desc_fr:
            return self.pillar_1_desc_fr
        return self.pillar_1_desc_en

    @property
    def pillar_2_title(self):
        lang = get_language()
        if lang == 'fr' and self.pillar_2_title_fr:
            return self.pillar_2_title_fr
        return self.pillar_2_title_en

    @property
    def pillar_2_desc(self):
        lang = get_language()
        if lang == 'fr' and self.pillar_2_desc_fr:
            return self.pillar_2_desc_fr
        return self.pillar_2_desc_en

    @property
    def pillar_3_title(self):
        lang = get_language()
        if lang == 'fr' and self.pillar_3_title_fr:
            return self.pillar_3_title_fr
        return self.pillar_3_title_en

    @property
    def pillar_3_desc(self):
        lang = get_language()
        if lang == 'fr' and self.pillar_3_desc_fr:
            return self.pillar_3_desc_fr
        return self.pillar_3_desc_en

    @property
    def trust_line_1(self):
        lang = get_language()
        if lang == 'fr' and self.trust_line_1_fr:
            return self.trust_line_1_fr
        return self.trust_line_1_en

    @property
    def trust_line_2(self):
        lang = get_language()
        if lang == 'fr' and self.trust_line_2_fr:
            return self.trust_line_2_fr
        return self.trust_line_2_en

    @property
    def trust_line_3(self):
        lang = get_language()
        if lang == 'fr' and self.trust_line_3_fr:
            return self.trust_line_3_fr
        return self.trust_line_3_en


class PageView(models.Model):
    path = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.path


class ContactMessage(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=255, blank=True, null=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Message from {self.name} ({self.email})"
