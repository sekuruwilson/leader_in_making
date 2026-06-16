from django.db import migrations


def seed_site_settings(apps, schema_editor):
    SiteSettings = apps.get_model('core', 'SiteSettings')
    SiteSettings.objects.update_or_create(
        pk=1,
        defaults={
            'author_name': 'Serges Niyondiko',
            'author_bio_en': (
                "I am Serges Niyondiko, author, speaker, trainer, and coach in leadership "
                "and personal development.\n\n"
                "My mission is to help young people, leaders, students, entrepreneurs, and "
                "professionals to discover their potential, develop their leadership, "
                "overcome fear and doubt, build self-confidence, achieve their life mission, "
                "and positively influence their community.\n\n"
                "Through my conferences, training sessions, coaching programs, and books, "
                "I support individuals who aspire to become leaders capable of transforming "
                "their environment.\n\n"
                "I believe that every person has extraordinary potential waiting to be developed."
            ),
            'author_bio_fr': (
                "Je suis Serges Niyondiko, auteur, conférencier, formateur et coach en leadership "
                "et développement personnel.\n\n"
                "Ma mission est d'aider les jeunes, les leaders, les étudiants, les entrepreneurs "
                "et les professionnels à découvrir leur potentiel, développer leur leadership, "
                "surmonter la peur et le doute, développer leur confiance en soi, accomplir leur "
                "mission de vie et influencer positivement leur communauté.\n\n"
                "À travers mes conférences, formations, programmes de coaching et livres, "
                "j'accompagne des individus qui aspirent à devenir des leaders capables de "
                "transformer leur environnement.\n\n"
                "Je crois que chaque personne possède un potentiel extraordinaire qui attend d'être développé."
            ),
            'pillars_title_en': 'Service – Love – Sacrifice',
            'pillars_title_fr': 'Service – Amour – Sacrifice',
            'pillar_1_title_en': 'Service',
            'pillar_1_title_fr': 'Service',
            'pillar_1_desc_en': (
                "True leadership is built on service to others. The greatest leaders are those "
                "who dedicate themselves to uplifting those around them, putting the needs of "
                "their community above personal gain. Service is not a duty — it is a calling."
            ),
            'pillar_1_desc_fr': (
                "Le vrai leadership est fondé sur le service aux autres. Les plus grands leaders "
                "sont ceux qui se consacrent à élever les personnes autour d'eux, plaçant les "
                "besoins de leur communauté au-dessus du gain personnel. Le service n'est pas "
                "un devoir — c'est une vocation."
            ),
            'pillar_2_title_en': 'Love',
            'pillar_2_title_fr': 'Amour',
            'pillar_2_desc_en': (
                "Leading with love means caring deeply for the people you serve. It is the "
                "foundation of trust, compassion, and genuine influence that transforms "
                "communities. Love is the engine of every great leadership journey."
            ),
            'pillar_2_desc_fr': (
                "Diriger avec amour signifie se soucier profondément des personnes que vous "
                "servez. C'est le fondement de la confiance, de la compassion et de l'influence "
                "authentique qui transforme les communautés. L'amour est le moteur de tout "
                "grand parcours de leadership."
            ),
            'pillar_3_title_en': 'Sacrifice',
            'pillar_3_title_fr': 'Sacrifice',
            'pillar_3_desc_en': (
                "Every great leader understands that growth requires sacrifice. The willingness "
                "to give up comfort for purpose is what separates extraordinary leaders from the "
                "ordinary. Sacrifice is the price of meaningful impact."
            ),
            'pillar_3_desc_fr': (
                "Chaque grand leader comprend que la croissance exige du sacrifice. La volonté "
                "de renoncer au confort pour un but plus grand est ce qui distingue les leaders "
                "extraordinaires des ordinaires. Le sacrifice est le prix d'un impact significatif."
            ),
            'trust_line_1_en': 'Africa & Worldwide',
            'trust_line_1_fr': 'Afrique & International',
            'trust_line_2_en': 'EN & FR',
            'trust_line_2_fr': 'FR & EN',
            'trust_line_3_en': 'Author · Speaker · Coach',
            'trust_line_3_fr': 'Auteur · Conférencier · Coach',
        }
    )


def seed_testimonials(apps, schema_editor):
    Testimonial = apps.get_model('books', 'Testimonial')
    entries = [
        {
            'reviewer_name': 'Conference Participant',
            'reviewer_role': 'Young Professional',
            'reviewer_city': 'Kigali',
            'content_en': (
                'This training changed the way I see leadership. Serges has a unique ability '
                'to inspire and equip you with practical tools you can apply immediately.'
            ),
            'content_fr': (
                'Cette formation a changé ma façon de voir le leadership. Serges a une capacité '
                'unique à inspirer et à vous doter d\'outils pratiques que vous pouvez appliquer immédiatement.'
            ),
            'is_featured': True,
        },
        {
            'reviewer_name': 'Coaching Client',
            'reviewer_role': 'Entrepreneur',
            'reviewer_city': 'Rwanda',
            'content_en': (
                'The coaching helped me regain confidence in myself. I now approach challenges '
                'with a completely different mindset. Truly life-changing.'
            ),
            'content_fr': (
                'Le coaching m\'a aidé à retrouver confiance en moi. J\'aborde maintenant les '
                'défis avec un état d\'esprit complètement différent. Vraiment transformateur.'
            ),
            'is_featured': True,
        },
        {
            'reviewer_name': 'Book Reader',
            'reviewer_role': 'Student',
            'reviewer_city': 'Africa',
            'content_en': (
                'The book "Leader in the Making" helped me discover my potential. It is a '
                'must-read for anyone who wants to grow as a leader and make a real difference.'
            ),
            'content_fr': (
                'Le livre "Leader en Herbe" m\'a aidé à découvrir mon potentiel. C\'est une '
                'lecture incontournable pour quiconque veut se développer en tant que leader '
                'et faire une vraie différence.'
            ),
            'is_featured': True,
        },
    ]
    for data in entries:
        Testimonial.objects.get_or_create(
            reviewer_name=data['reviewer_name'],
            defaults=data,
        )


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_pageview'),
        ('books', '0002_order'),
    ]

    operations = [
        migrations.RunPython(seed_site_settings, migrations.RunPython.noop),
        migrations.RunPython(seed_testimonials, migrations.RunPython.noop),
    ]
