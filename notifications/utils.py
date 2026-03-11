from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings


def send_order_confirmation_email(order):
    subject = f'Order Confirmation - {order.order_number}'
    message = render_to_string('notifications/emails/order_confirmation.html', {
        'order': order,
    })
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [order.email],
        fail_silently=True,
    )


def send_status_update_email(order, old_status, new_status):
    subject = f'Order {order.order_number} - Status Updated'
    message = render_to_string('notifications/emails/order_status_update.html', {
        'order': order,
        'old_status': old_status,
        'new_status': new_status,
    })
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [order.email],
        fail_silently=True,
    )


def send_welcome_email(user):
    subject = 'Welcome to Our eCommerce Platform!'
    message = render_to_string('notifications/emails/welcome.html', {
        'user': user,
    })
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=True,
    )
