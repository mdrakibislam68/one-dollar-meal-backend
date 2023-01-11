from backend import celery_app
from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string


@celery_app.task()
def send_account_activate_email(to, context, from_email=settings.DEFAULT_FROM_EMAIL):
    html_version = 'account/email/email-activate.html'
    html_message = render_to_string(html_version, context=context)
    email_subject = 'Onedollermeal | Account Activation'
    message = EmailMessage(email_subject, html_message, from_email, [to])
    message.content_subtype = 'html'
    message.send()


@celery_app.task()
def send_account_reset_password_email(to, context, from_email=settings.DEFAULT_FROM_EMAIL):
    html_version = 'account/email/email-reset-password.html'
    html_message = render_to_string(html_version, context=context)
    email_subject = 'Onedollermeal | Reset Password'
    message = EmailMessage(email_subject, html_message, from_email, [to])
    message.content_subtype = 'html'
    message.send()


@celery_app.task()
def send_account_approved_email(to, context, from_email=settings.DEFAULT_FROM_EMAIL):
    html_version = 'account/email/email-account-approved.html'
    html_message = render_to_string(html_version, context=context)
    email_subject = 'Onedollermeal | Account Approved'
    message = EmailMessage(email_subject, html_message, from_email, [to])
    message.content_subtype = 'html'
    message.send()


@celery_app.task()
def send_account_succssfully_register(to,context, from_email=settings.DEFAULT_FROM_EMAIL):
    html_version = 'account/email/email-account-successfully-register.html'
    html_message = render_to_string(html_version, context=context)
    email_subject = 'Onedollermeal | Account Register'
    message = EmailMessage(email_subject, html_message, from_email, [to])
    message.content_subtype = 'html'
    message.send()
