from django.shortcuts import render, redirect
from django.views.generic import TemplateView, View
from django.contrib import messages
from django.utils.translation import gettext as _
from .models import SiteSettings, ContactMessage
from books.models import Book, Testimonial
from articles.models import Article

class HomeView(TemplateView):
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Fetch featured book, or fallback to the latest published book
        featured = Book.objects.filter(is_published=True, is_featured=True).first()
        if not featured:
            featured = Book.objects.filter(is_published=True).first()
        
        context['featured_book'] = featured
        context['latest_articles'] = Article.objects.filter(is_published=True)[:3]
        context['featured_testimonials'] = Testimonial.objects.filter(is_featured=True)[:6]
        return context

class AboutView(TemplateView):
    template_name = 'core/about.html'


class ServicesView(TemplateView):
    template_name = 'core/services.html'


class ContactView(View):
    def get(self, request, *args, **kwargs):
        # Allow direct access to a separate contact page if needed, or redirect home
        return render(request, 'core/contact.html')

    def post(self, request, *args, **kwargs):
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject', '')
        message = request.POST.get('message')

        if not name or not email or not message:
            error_msg = _("Please fill in all required fields.")
            if request.headers.get('HX-Request'):
                return render(request, 'core/partials/contact_form.html', {
                    'error': error_msg,
                    'name': name,
                    'email': email,
                    'subject': subject,
                    'message': message
                })
            messages.error(request, error_msg)
            return redirect('core:contact')

        ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )

        if request.headers.get('HX-Request'):
            return render(request, 'core/partials/contact_success.html')

        messages.success(request, _("Thank you for your message! Serges will get back to you soon."))
        return redirect('core:contact')
