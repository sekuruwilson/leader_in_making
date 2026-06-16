import json
import hmac
import hashlib
import logging

from django.views.generic import ListView, DetailView, View
from django.shortcuts import render, redirect, get_object_or_404
from django.http import FileResponse, Http404, JsonResponse
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.translation import gettext as _
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import Book, PurchaseRecord, CheckoutSession

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# Bookstore
# ─────────────────────────────────────────────

class BookstoreView(ListView):
    model = Book
    template_name = 'books/bookstore.html'
    context_object_name = 'books'

    def get_queryset(self):
        return Book.objects.filter(is_published=True)


class BookDetailView(DetailView):
    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['testimonials'] = self.object.testimonials.all()
        context['payment_ready'] = bool(getattr(settings, 'FLYWIRE_API_KEY', ''))
        return context


# ─────────────────────────────────────────────
# Access link system
# ─────────────────────────────────────────────

class RequestAccessView(View):
    template_name = 'books/request_access.html'

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name)

    def post(self, request, *args, **kwargs):
        email = request.POST.get('email', '').strip().lower()
        if not email:
            return render(request, self.template_name, {'error': _("Please enter your email address.")})

        records = PurchaseRecord.objects.filter(
            email__iexact=email, is_active=True
        ).select_related('book')

        if records.exists():
            for record in records:
                record.refresh_token(hours=48)
                self._send_access_email(request, record)

        return render(request, self.template_name, {'sent': True, 'email': email})

    def _send_access_email(self, request, record):
        access_url = request.build_absolute_uri(
            f"/en/books/access/{record.access_token}/"
        )
        context = {
            'record': record, 'book': record.book,
            'access_url': access_url, 'author_name': 'Serges Niyondiko',
        }
        subject = _("Your access to %(title)s") % {'title': record.book.title_en}
        text_body = render_to_string('books/emails/access_link.txt', context)
        html_body = render_to_string('books/emails/access_link.html', context)
        msg = EmailMultiAlternatives(
            subject=subject, body=text_body,
            from_email=settings.DEFAULT_FROM_EMAIL, to=[record.email],
        )
        msg.attach_alternative(html_body, "text/html")
        msg.send(fail_silently=True)


class BookAccessView(View):
    def get(self, request, token):
        try:
            record = PurchaseRecord.objects.select_related('book').get(
                access_token=token, is_active=True,
            )
        except PurchaseRecord.DoesNotExist:
            return render(request, 'books/access_invalid.html', status=410)
        if not record.is_token_valid:
            return render(request, 'books/access_expired.html', {'email': record.email}, status=410)
        return render(request, 'books/access.html', {'record': record, 'book': record.book, 'token': token})


class BookDownloadView(View):
    def get(self, request, token):
        try:
            record = PurchaseRecord.objects.select_related('book').get(
                access_token=token, is_active=True,
            )
        except PurchaseRecord.DoesNotExist:
            raise Http404
        if not record.is_token_valid:
            return redirect('books:request_access')
        book = record.book
        if not book.book_file:
            return render(request, 'books/access.html', {
                'record': record, 'book': book, 'token': token, 'no_file': True,
            })
        filename = f"{book.title_en}.pdf"
        response = FileResponse(book.book_file.open('rb'), as_attachment=True)
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response


# ─────────────────────────────────────────────
# Payment checkout (Flywire-ready)
# ─────────────────────────────────────────────

def _send_purchase_confirmation(request, purchase_record):
    """Send the access link email after confirmed payment."""
    purchase_record.refresh_token(hours=72)
    access_url = request.build_absolute_uri(
        f"/en/books/access/{purchase_record.access_token}/"
    )
    context = {
        'record': purchase_record, 'book': purchase_record.book,
        'access_url': access_url, 'author_name': 'Serges Niyondiko',
    }
    subject = _("Your purchase confirmed — %(title)s") % {'title': purchase_record.book.title_en}
    text_body = render_to_string('books/emails/access_link.txt', context)
    html_body = render_to_string('books/emails/access_link.html', context)
    msg = EmailMultiAlternatives(
        subject=subject, body=text_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[purchase_record.email],
    )
    msg.attach_alternative(html_body, "text/html")
    msg.send(fail_silently=True)


def _create_flywire_payment_url(session, request):
    """
    Call Flywire API to create a hosted payment page.
    Returns checkout URL or None if Flywire is not configured.
    """
    import requests as http_requests

    api_key  = getattr(settings, 'FLYWIRE_API_KEY', '')
    env_slug = getattr(settings, 'FLYWIRE_ENV', '')

    if not api_key or not env_slug:
        return None

    return_url = request.build_absolute_uri(
        f"/en/books/checkout/return/?session={session.session_id}"
    )
    name_parts = session.buyer_name.strip().split(maxsplit=1)
    payload = {
        "type": "ecommerce",
        "amount": float(session.amount),
        "currency": session.currency,
        "return_url": return_url,
        "order_id": str(session.session_id),
        "description": f"Purchase: {session.book.title_en}",
        "customer": {
            "email": session.buyer_email,
            "first_name": name_parts[0],
            "last_name": name_parts[1] if len(name_parts) > 1 else "",
        },
    }
    try:
        resp = http_requests.post(
            f"https://{env_slug}.flywire.com/api/v3/payments",
            json=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get('checkout_url') or data.get('payment_url')
    except Exception as exc:
        logger.error("Flywire API error: %s", exc)
        return None


class CheckoutView(View):
    template_name = 'books/checkout.html'

    def get(self, request, slug):
        book = get_object_or_404(Book, slug=slug, is_published=True)
        return render(request, self.template_name, {'book': book})

    def post(self, request, slug):
        book = get_object_or_404(Book, slug=slug, is_published=True)
        name  = request.POST.get('buyer_name', '').strip()
        email = request.POST.get('buyer_email', '').strip().lower()

        if not name or not email:
            return render(request, self.template_name, {
                'book': book,
                'error': _("Please fill in your name and email."),
                'buyer_name': name, 'buyer_email': email,
            })

        # Create checkout session
        session = CheckoutSession.objects.create(
            book=book,
            buyer_name=name,
            buyer_email=email,
            amount=book.price,
            currency='USD',
        )

        # Try Flywire
        payment_url = _create_flywire_payment_url(session, request)
        if payment_url:
            return redirect(payment_url)

        # Flywire not yet configured — show pending page
        return render(request, 'books/checkout_pending.html', {
            'book': book, 'session': session,
        })


class CheckoutReturnView(View):
    """Flywire redirects the buyer back here after payment."""

    def get(self, request):
        session_id = request.GET.get('session')
        if not session_id:
            return redirect('books:bookstore')

        try:
            session = CheckoutSession.objects.select_related('book').get(session_id=session_id)
        except CheckoutSession.DoesNotExist:
            return redirect('books:bookstore')

        if session.status == CheckoutSession.STATUS_PAID:
            # Already processed
            return render(request, 'books/checkout_success.html', {'book': session.book})

        # Payment status uncertain — show processing page
        return render(request, 'books/checkout_processing.html', {'session': session})


@method_decorator(csrf_exempt, name='dispatch')
class PaymentWebhookView(View):
    """
    Flywire sends a POST webhook here when payment is confirmed.
    Validates signature, marks session paid, creates PurchaseRecord, sends email.
    """

    def post(self, request):
        # Signature validation (when FLYWIRE_WEBHOOK_SECRET is set)
        secret = getattr(settings, 'FLYWIRE_WEBHOOK_SECRET', '')
        if secret:
            sig_header = request.headers.get('X-Flywire-Signature', '')
            expected   = hmac.new(
                secret.encode(), request.body, hashlib.sha256
            ).hexdigest()
            if not hmac.compare_digest(sig_header, expected):
                return JsonResponse({'error': 'invalid signature'}, status=401)

        try:
            payload = json.loads(request.body)
        except (ValueError, KeyError):
            return JsonResponse({'error': 'bad payload'}, status=400)

        order_id   = payload.get('order_id') or payload.get('metadata', {}).get('session_id')
        fw_pay_id  = payload.get('id') or payload.get('payment_id', '')
        status_raw = payload.get('status', '')

        if not order_id:
            return JsonResponse({'ok': True})  # unknown event, ignore

        try:
            session = CheckoutSession.objects.select_related('book').get(session_id=order_id)
        except CheckoutSession.DoesNotExist:
            return JsonResponse({'error': 'session not found'}, status=404)

        if status_raw in ('completed', 'paid', 'captured') and session.status != CheckoutSession.STATUS_PAID:
            session.status = CheckoutSession.STATUS_PAID
            session.flywire_payment_id = fw_pay_id
            session.save(update_fields=['status', 'flywire_payment_id', 'updated_at'])

            # Create PurchaseRecord → sends access email
            record, created = PurchaseRecord.objects.get_or_create(
                email=session.buyer_email,
                book=session.book,
                defaults={'notes': f'Flywire payment {fw_pay_id}'},
            )
            _send_purchase_confirmation(request, record)

        elif status_raw in ('failed', 'cancelled', 'rejected'):
            session.status = CheckoutSession.STATUS_FAILED
            session.save(update_fields=['status', 'updated_at'])

        return JsonResponse({'ok': True})
