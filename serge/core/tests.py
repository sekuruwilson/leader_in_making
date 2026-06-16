from django.test import TestCase
from django.urls import reverse
from core.models import SiteSettings, ContactMessage
from books.models import Book, Testimonial
from articles.models import Article
from newsletter.models import Subscriber
from django.utils.translation import activate

class TranslationFallbackTestCase(TestCase):
    def test_book_translation_fallback(self):
        # Create a book with only English fields
        book = Book.objects.create(
            title_en="English Title",
            slug="english-title",
            description_en="English Description",
            whatsapp_link="https://wa.me/250788000000",
            learn_points_en="Benefit 1\nBenefit 2"
        )
        
        # Test default language (en)
        activate('en')
        self.assertEqual(book.title, "English Title")
        self.assertEqual(book.description, "English Description")
        
        # Test fallback language (fr) - should return English since French is empty
        activate('fr')
        self.assertEqual(book.title, "English Title")
        self.assertEqual(book.description, "English Description")

        # Update French fields
        book.title_fr = "Titre Français"
        book.description_fr = "Description Française"
        book.save()

        # Test French translation
        self.assertEqual(book.title, "Titre Français")
        self.assertEqual(book.description, "Description Française")


class SingletonSettingsTestCase(TestCase):
    def test_singleton_behavior(self):
        # SiteSettings is a singleton, meaning get_solo() always returns the same object with pk=1
        settings1 = SiteSettings.get_solo()
        settings1.author_name = "Serges"
        settings1.save()

        settings2 = SiteSettings.get_solo()
        self.assertEqual(settings2.author_name, "Serges")
        self.assertEqual(settings1.pk, settings2.pk)
        
        # Attempting to save a second instance should overwrite the first
        new_settings = SiteSettings(author_name="Dupont")
        new_settings.save()
        self.assertEqual(SiteSettings.objects.count(), 1)
        self.assertEqual(SiteSettings.get_solo().author_name, "Dupont")


class ContactMessageFormTestCase(TestCase):
    def test_contact_submission(self):
        contact_url = reverse('core:contact')
        response = self.client.post(contact_url, {
            'name': 'Test User',
            'email': 'test@example.com',
            'message': 'Hello from unit test'
        })
        self.assertEqual(response.status_code, 302)  # Redirects back
        self.assertEqual(ContactMessage.objects.count(), 1)
        
        msg = ContactMessage.objects.first()
        self.assertEqual(msg.name, 'Test User')
        self.assertEqual(msg.email, 'test@example.com')
        self.assertEqual(msg.message, 'Hello from unit test')
