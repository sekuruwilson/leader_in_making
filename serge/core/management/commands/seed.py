from django.core.management.base import BaseCommand
from core.models import SiteSettings
from books.models import Book, Testimonial
from articles.models import Article

class Command(BaseCommand):
    help = 'Seeds the database with initial bilingual content for the platform'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        # 1. Seed Site Settings
        settings = SiteSettings.get_solo()
        settings.author_name = "Serges Niyondiko"
        settings.author_bio_en = (
            "Serges Niyondiko is a leadership coach, author, and speaker based in Kigali, Rwanda.\n\n"
            "He is dedicated to helping individuals and organizations awaken their inner leadership potential. "
            "Through his writings, workshops, and coaching programs, Serges teaches the principles of self-mastery, "
            "discipline, and ethical influence. His mission is to raise a new generation of disciplined, integrity-driven leaders "
            "who lead by example and inspire positive change in their communities."
        )
        settings.author_bio_fr = (
            "Serges Niyondiko est un coach de leadership, auteur et conférencier basé à Kigali, au Rwanda.\n\n"
            "Il se consacre à aider les individus et les organisations à éveiller leur potentiel de leadership intérieur. "
            "À travers ses écrits, ses ateliers et ses programmes de coaching, Serges enseigne les principes de la maîtrise de soi, "
            "de la discipline et de l'influence éthique. Sa mission est de former une nouvelle génération de leaders disciplinés "
            "et intègres, qui prêchent par l'exemple et inspirent des changements positifs dans leurs communautés."
        )
        settings.pillars_title_en = "Three Leadership Pillars"
        settings.pillars_title_fr = "Trois Piliers du Leadership"
        
        settings.pillar_1_title_en = "Lead Yourself First"
        settings.pillar_1_title_fr = "Dirigez-vous D'abord"
        settings.pillar_1_desc_en = "Leadership begins within. If you cannot govern your own choices, habits, and mindset, you lack the authority to direct others. Character is built in private."
        settings.pillar_1_desc_fr = "Le leadership commence de l'intérieur. Si vous ne pouvez pas gouverner vos propres choix, habitudes et état d'esprit, vous n'avez pas l'autorité nécessaire pour diriger les autres."
        
        settings.pillar_2_title_en = "Discipline Over Motivation"
        settings.pillar_2_title_fr = "La Discipline sur la Motivation"
        settings.pillar_2_desc_en = "Motivation gets you started, but discipline keeps you going. True progress is forged in consistent, daily action, even when the feeling has left you."
        settings.pillar_2_desc_fr = "La motivation vous met sur la voie, mais la discipline vous fait avancer. Les véritables progrès se forgent dans une action quotidienne et cohérente."
        
        settings.pillar_3_title_en = "Influence Through Integrity"
        settings.pillar_3_title_fr = "L'influence par l'Intégrité"
        settings.pillar_3_desc_en = "True leaders do not coerce or control; they build trust. Integrity is the currency of influence. Align your words with your actions to make a lasting impact."
        settings.pillar_3_desc_fr = "Les vrais leaders ne contraignent ni ne contrôlent ; ils instaurent la confiance. L'intégrité est la monnaie de l'influence. Alignez vos paroles sur vos actions."
        
        settings.trust_line_1_en = "1,200+ Readers"
        settings.trust_line_1_fr = "1 200+ Lecteurs"
        settings.trust_line_2_en = "Bilingual Edition"
        settings.trust_line_2_fr = "Édition Bilingue"
        settings.trust_line_3_en = "Rwanda & Worldwide"
        settings.trust_line_3_fr = "Rwanda & International"
        
        settings.social_facebook = "https://facebook.com"
        settings.social_instagram = "https://instagram.com"
        settings.social_linkedin = "https://linkedin.com"
        settings.global_whatsapp_link = "https://wa.me/250788000000?text=Hi%20Serges%2C%20I%20would%20like%20to%20order%20the%20book%20Leader%20in%20the%20Making."
        settings.save()
        self.stdout.write('- Site Settings seeded.')

        # 2. Seed Book
        book, created = Book.objects.get_or_create(
            slug='leader-in-the-making',
            defaults={
                'title_en': 'Leader in the Making',
                'title_fr': 'Leader en Devenir',
                'subtitle_en': 'Awaken the leader that lies within you',
                'subtitle_fr': 'Réveillez le leader qui sommeille en vous',
                'description_en': (
                    "Leader in the Making is a powerful blueprint for personal leadership. "
                    "In this book, Serges Niyondiko outlines the core habits and paradigms required to "
                    "transition from a follower to a person of influence. Packed with practical anecdotes, "
                    "scientific insights on habit formulation, and actionable advice, this book is designed "
                    "to help you build unbreakable self-discipline and step confidently into your purpose."
                ),
                'description_fr': (
                    "Leader en Devenir est un plan d'action puissant pour le leadership personnel. "
                    "Dans ce livre, Serges Niyondiko décrit les habitudes et les paradigmes fondamentaux requis pour "
                    "passer du statut de suiveur à celui de personne d'influence. Rempli d'anecdotes pratiques, "
                    "d'idées scientifiques sur la formation des habitudes et de conseils exploitables, ce livre est conçu "
                    "pour vous aider à bâtir une autodiscipline inébranlable."
                ),
                'price': 25.00,
                'whatsapp_link': "https://wa.me/250788000000?text=Hi%20Serges%2C%20I%20would%20like%20to%20order%20the%20book%20Leader%20in%20the%20Making.",
                'learn_points_en': (
                    "Master the art of self-governance and lead yourself first.\n"
                    "Build daily habits that make discipline automatic.\n"
                    "Earn the trust and respect of your peers through integrity.\n"
                    "Overcome the fear of failure and lead with clarity and vision."
                ),
                'learn_points_fr': (
                    "Maîtrisez l'art de l'auto-gouvernance et dirigez-vous d'abord.\n"
                    "Bâtissez des habitudes quotidiennes qui rendent la discipline automatique.\n"
                    "Gagnez la confiance et le respect de vos pairs grâce à l'intégrité.\n"
                    "Surmontez la peur de l'échec et dirigez avec clarté et vision."
                ),
                'who_is_it_for_en': (
                    "Aspiring Leaders & Students\n"
                    "Entrepreneurs & Business Owners\n"
                    "Anyone seeking personal growth"
                ),
                'who_is_it_for_fr': (
                    "Futurs Leaders et Étudiants\n"
                    "Entrepreneurs et Propriétaires d'Entreprises\n"
                    "Quiconque recherche une croissance personnelle"
                ),
                'table_of_contents_en': (
                    "Introduction: The Call to Lead\n"
                    "Chapter 1: Self-Mastery & Self-Governance\n"
                    "Chapter 2: The Discipline Advantage\n"
                    "Chapter 3: Leading with Integrity\n"
                    "Conclusion: Your Leadership Legacy"
                ),
                'table_of_contents_fr': (
                    "Introduction : L'appel à diriger\n"
                    "Chapitre 1 : Maîtrise de soi et auto-gouvernance\n"
                    "Chapitre 2 : L'avantage de la discipline\n"
                    "Chapitre 3 : Diriger avec intégrité\n"
                    "Conclusion : Votre héritage de leadership"
                ),
                'is_published': True,
                'is_featured': True
            }
        )
        self.stdout.write(f'- Book "Leader in the Making" (slug: {book.slug}) seeded.')

        # 3. Seed Testimonials
        if created or not Testimonial.objects.filter(book=book).exists():
            Testimonial.objects.create(
                book=book,
                reviewer_name="Olivier Mugisha",
                reviewer_role="Co-founder, TechRwanda",
                reviewer_city="Kigali, Rwanda",
                content_en="This book completely shifted how I view my daily routine. The concept of 'leading yourself first' is gold.",
                content_fr="Ce livre a complètement changé ma routine quotidienne. Le concept de 'se diriger d'abord' est de l'or pur.",
                is_featured=True
            )
            Testimonial.objects.create(
                book=book,
                reviewer_name="Marie-Claire Uwera",
                reviewer_role="Executive Director",
                reviewer_city="Butare, Rwanda",
                content_en="A literary masterpiece on character formulation. Serges' insights are simple yet deeply transformative.",
                content_fr="Un chef-d'œuvre littéraire sur la formation du caractère. Les idées de Serges sont simples mais transformatrices.",
                is_featured=True
            )
            Testimonial.objects.create(
                book=book,
                reviewer_name="Dr. David Kamau",
                reviewer_role="Leadership Researcher",
                reviewer_city="Nairobi, Kenya",
                content_en="Brilliant and highly practical! Serges models the very principles he teaches in this book.",
                content_fr="Brillant et très pratique ! Serges incarne les principes mêmes qu'il enseigne dans ce livre.",
                is_featured=True
            )
            self.stdout.write('- Testimonials seeded.')

        # 4. Seed Articles
        art1, c1 = Article.objects.get_or_create(
            slug='secret-unshakable-self-discipline',
            defaults={
                'title_en': 'The Secret to Unshakable Self-Discipline',
                'title_fr': "Le Secret d'une Autodiscipline Inébranlable",
                'excerpt_en': "Motivation gets you started, but discipline keeps you going. Learn the three key habits to build self-governance.",
                'excerpt_fr': "La motivation vous met sur la voie, mais la discipline vous fait avancer. Découvrez les trois habitudes clés pour bâtir l'auto-gouvernance.",
                'content_en': (
                    "<p class='mb-4'>We often look at disciplined people and assume they possess superhuman willpower. "
                    "However, science and experience show that discipline is not an innate trait; it is a muscle that can be trained.</p>"
                    "<h3 class='text-xl font-bold text-navy mt-6 mb-2'>1. Start with Small Commitments</h3>"
                    "<p class='mb-4'>The biggest mistake people make when trying to build discipline is setting goals that are too large, too quickly. "
                    "Start by making a commitment so small that failure is nearly impossible. Read one page a day, write one paragraph, or wake up 10 minutes earlier.</p>"
                    "<h3 class='text-xl font-bold text-navy mt-6 mb-2'>2. Design Your Environment</h3>"
                    "<p class='mb-4'>Discipline is easier when temptations are removed. If you want to write a book, close the tabs that distract you. "
                    "If you want to focus on leadership strategy, schedule block time on your calendar where notification sounds are completely muted.</p>"
                    "<h3 class='text-xl font-bold text-navy mt-6 mb-2'>3. Focus on Identity, Not Just Goals</h3>"
                    "<p class='mb-4'>In <i>Atomic Habits</i>, James Clear notes that lasting behavior change is identity change. "
                    "Don't just set a goal to 'write a blog'; build the identity of 'being a writer'. Act like the leader you want to become today.</p>"
                ),
                'content_fr': (
                    "<p class='mb-4'>Nous regardons souvent les gens disciplinés en pensant qu'ils possèdent une volonté surhumaine. "
                    "Pourtant, la science et l'expérience prouvent que la discipline n'est pas innée ; c'est un muscle qui s'entraîne.</p>"
                    "<h3 class='text-xl font-bold text-navy mt-6 mb-2'>1. Commencez par de petits engagements</h3>"
                    "<p class='mb-4'>La plus grande erreur est de fixer des objectifs trop ambitieux, trop vite. Commencez petit. "
                    "Engagez-vous sur une action si minime que l'échec est presque impossible. Lisez une page par jour, écrivez un paragraphe...</p>"
                    "<h3 class='text-xl font-bold text-navy mt-6 mb-2'>2. Créez un environnement propice</h3>"
                    "<p class='mb-4'>La discipline est plus facile lorsque les distractions sont éliminées. Si vous voulez écrire, fermez les réseaux sociaux.</p>"
                    "<h3 class='text-xl font-bold text-navy mt-6 mb-2'>3. Concentrez-vous sur l'identité</h3>"
                    "<p class='mb-4'>Le changement de comportement durable est un changement d'identité. Ne dites pas simplement 'je veux écrire' ; dites 'je suis un écrivain'.</p>"
                ),
                'is_published': True
            }
        )

        art2, c2 = Article.objects.get_or_create(
            slug='influence-vs-control-integrity-model',
            defaults={
                'title_en': 'Influence vs Control: The Integrity Model',
                'title_fr': 'Influence vs Contrôle : Le Modèle de l\'Intégrité',
                'excerpt_en': "True leadership is about trust, not authority. Here is how to grow your influence through consistent character.",
                'excerpt_fr': "Le véritable leadership est une question de confiance, pas d'autorité. Voici comment développer votre influence grâce à un caractère cohérent.",
                'content_en': (
                    "<p class='mb-4'>Many people in authority confuse control with leadership. They believe that because they hold a title, "
                    "others will automatically follow them. However, true leadership is based on influence, not control.</p>"
                    "<p class='mb-4'>Control relies on compliance, power, and fear. Influence, on the other hand, is built on trust, respect, "
                    "and alignment of values. When you control people, they do the bare minimum required. When you influence them, they give their best effort.</p>"
                    "<h3 class='text-xl font-bold text-navy mt-6 mb-2'>How to Build Influence:</h3>"
                    "<ul class='list-disc pl-6 mb-4 space-y-2'>"
                    "<li><b>Model the Behavior:</b> Never ask others to do what you are unwilling to do yourself. Walk the talk.</li>"
                    "<li><b>Listen Generously:</b> Influence begins with understanding. Seek first to understand, then to be understood.</li>"
                    "<li><b>Keep Your Commitments:</b> Trust is fragile. If you say you will do something, make sure you deliver.</li>"
                    "</ul>"
                ),
                'content_fr': (
                    "<p class='mb-4'>De nombreuses personnes en position d'autorité confondent contrôle et leadership. "
                    "Elles croient qu'un titre suffit à faire d'elles des leaders. Pourtant, le vrai leadership repose sur l'influence.</p>"
                    "<p class='mb-4'>Le contrôle s'appuie sur la conformité et la peur. L'influence repose sur la confiance et le respect.</p>"
                    "<h3 class='text-xl font-bold text-navy mt-6 mb-2'>Comment bâtir l'influence :</h3>"
                    "<ul class='list-disc pl-6 mb-4 space-y-2'>"
                    "<li><b>Soyez un modèle :</b> Ne demandez jamais ce que vous n'êtes pas prêt à faire.</li>"
                    "<li><b>Écoutez avec attention :</b> L'influence commence par la compréhension mutuelle.</li>"
                    "<li><b>Tenez vos promesses :</b> La confiance est fragile. Respectez vos engagements.</li>"
                    "</ul>"
                ),
                'is_published': True
            }
        )

        art3, c3 = Article.objects.get_or_create(
            slug='lead-yourself-first-mirror-principle',
            defaults={
                'title_en': 'Lead Yourself First: The Mirror Principle',
                'title_fr': 'Se Diriger d\'Abord : Le Principe du Miroir',
                'excerpt_en': "Before you look at the window to judge others, look at the mirror to govern yourself. Leadership starts with self-management.",
                'excerpt_fr': "Avant de regarder par la fenêtre pour juger les autres, regardez dans le miroir pour vous gouverner. Le leadership commence par l'auto-gestion.",
                'content_en': (
                    "<p class='mb-4'>We cannot lead others beyond where we have led ourselves. The mirror principle teaches us that our team's performance mirrors our own habits.</p>"
                    "<p class='mb-4'>If a leader lacks discipline, the organization will reflect that chaos. If a leader lacks integrity, "
                    "duplicity will become the culture. Therefore, the primary focus of any leader must be self-management.</p>"
                    "<h3 class='text-xl font-bold text-navy mt-6 mb-2'>The Mirror Test</h3>"
                    "<p class='mb-4'>Ask yourself: If everyone in my organization worked with the same energy, discipline, and integrity that I do today, "
                    "would we succeed or fail? The answer is your true leadership temperature.</p>"
                ),
                'content_fr': (
                    "<p class='mb-4'>Nous ne pouvons pas diriger les autres au-delà de là où nous nous sommes dirigés nous-mêmes. Le principe du miroir nous enseigne que notre équipe reflète nos propres habitudes.</p>"
                    "<p class='mb-4'>Si un leader manque de discipline, l'organisation reflétera ce chaos. Le premier travail est donc la gestion de soi.</p>"
                ),
                'is_published': True
            }
        )
        self.stdout.write('- Articles seeded.')

        self.stdout.write(self.style.SUCCESS('Database seeding completed successfully!'))
