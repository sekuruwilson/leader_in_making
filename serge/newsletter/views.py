import logging
from django.shortcuts import render, redirect
from django.views import View
from django.urls import reverse
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.utils.translation import gettext as _
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .models import Subscriber

logger = logging.getLogger(__name__)


def _send_verification_email(request, subscriber):
    """Send HTML + plain-text verification email. Returns True on success."""
    verify_url = request.build_absolute_uri(
        reverse('newsletter:verify_email', kwargs={'token': subscriber.verification_token})
    )

    subject = _("Confirm Your Subscription — Leader in the Making")

    text_body = _(
        "Hello,\n\n"
        "Thank you for subscribing to Serges Niyondiko's leadership newsletter.\n"
        "Please click the link below to confirm your subscription:\n\n"
        "{url}\n\n"
        "If you did not request this, you can safely ignore this email.\n\n"
        "Best regards,\n"
        "Serges Niyondiko Team"
    ).format(url=verify_url)

    html_body = f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{subject}</title>
</head>
<body style="margin:0;padding:0;background:#f8f7f4;font-family:'Source Sans 3',Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f8f7f4;padding:40px 16px;">
    <tr><td align="center">
      <table width="560" cellpadding="0" cellspacing="0" style="background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,.08);">

        <!-- Header -->
        <tr>
          <td style="background:#1a2e4a;padding:36px 40px;text-align:center;">
            <p style="margin:0;font-family:Georgia,serif;font-size:22px;font-weight:700;color:#D4AF37;letter-spacing:.5px;">
              Serges Niyondiko
            </p>
            <p style="margin:6px 0 0;font-size:12px;color:#94a3b8;letter-spacing:1.5px;text-transform:uppercase;">
              Leader in the Making
            </p>
          </td>
        </tr>

        <!-- Body -->
        <tr>
          <td style="padding:44px 40px 36px;">
            <h1 style="margin:0 0 16px;font-family:Georgia,serif;font-size:24px;font-weight:700;color:#1a2e4a;line-height:1.3;">
              Almost Done!
            </h1>
            <p style="margin:0 0 12px;font-size:15px;color:#475569;line-height:1.7;">
              Thank you for subscribing to exclusive leadership insights, articles, and book updates from Serges Niyondiko.
            </p>
            <p style="margin:0 0 32px;font-size:15px;color:#475569;line-height:1.7;">
              Click the button below to confirm your email address and activate your subscription:
            </p>

            <!-- CTA Button -->
            <table cellpadding="0" cellspacing="0" width="100%">
              <tr>
                <td align="center">
                  <a href="{verify_url}"
                     style="display:inline-block;background:#D4AF37;color:#1a2e4a;font-size:15px;font-weight:700;text-decoration:none;padding:14px 36px;border-radius:8px;letter-spacing:.3px;">
                    Confirm My Subscription
                  </a>
                </td>
              </tr>
            </table>

            <p style="margin:32px 0 8px;font-size:12px;color:#94a3b8;line-height:1.6;">
              Button not working? Copy and paste this link into your browser:
            </p>
            <p style="margin:0;font-size:12px;color:#1a2e4a;word-break:break-all;">
              <a href="{verify_url}" style="color:#1a2e4a;">{verify_url}</a>
            </p>
          </td>
        </tr>

        <!-- Footer -->
        <tr>
          <td style="background:#f1f0ec;padding:24px 40px;text-align:center;border-top:1px solid #e2e8f0;">
            <p style="margin:0;font-size:12px;color:#94a3b8;line-height:1.6;">
              If you did not request this subscription, simply ignore this email — no action is needed.
            </p>
            <p style="margin:8px 0 0;font-size:11px;color:#cbd5e1;">
              &copy; Serges Niyondiko. All rights reserved.
            </p>
          </td>
        </tr>

      </table>
    </td></tr>
  </table>
</body>
</html>
"""

    email = EmailMultiAlternatives(
        subject=subject,
        body=text_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[subscriber.email],
    )
    email.attach_alternative(html_body, "text/html")

    try:
        email.send(fail_silently=False)
        return True
    except Exception as exc:
        logger.error("Newsletter verification email failed for %s: %s", subscriber.email, exc)
        return False


class SubscribeView(View):
    def post(self, request, *args, **kwargs):
        email = request.POST.get('email', '').strip().lower()

        try:
            validate_email(email)
        except ValidationError:
            error_msg = _("Please enter a valid email address.")
            if request.headers.get('HX-Request'):
                return render(request, 'newsletter/partials/signup_form.html', {'error': error_msg, 'email': email})
            return render(request, 'newsletter/subscribe_status.html', {'error': error_msg})

        subscriber, created = Subscriber.objects.get_or_create(email=email)

        if subscriber.is_verified:
            msg = _("You are already subscribed to our mailing list!")
            if request.headers.get('HX-Request'):
                return render(request, 'newsletter/partials/signup_success.html', {'message': msg})
            return render(request, 'newsletter/subscribe_status.html', {'message': msg})

        sent = _send_verification_email(request, subscriber)

        if sent:
            success_msg = _("Verification link sent! Please check your inbox to confirm your subscription.")
            if request.headers.get('HX-Request'):
                return render(request, 'newsletter/partials/signup_success.html', {'message': success_msg})
            return render(request, 'newsletter/subscribe_status.html', {'message': success_msg})
        else:
            error_msg = _(
                "We couldn't send the verification email right now. "
                "Please try again in a few minutes or contact us directly."
            )
            if request.headers.get('HX-Request'):
                return render(request, 'newsletter/partials/signup_form.html', {'error': error_msg, 'email': email})
            return render(request, 'newsletter/subscribe_status.html', {'error': error_msg})


class VerifyEmailView(View):
    def get(self, request, token, *args, **kwargs):
        try:
            subscriber = Subscriber.objects.get(verification_token=token)
            subscriber.is_verified = True
            subscriber.save()
            return render(request, 'newsletter/verification_success.html')
        except (Subscriber.DoesNotExist, ValidationError):
            return render(request, 'newsletter/verification_error.html')
