from celery import shared_task
from django.core.mail import send_mail
from django.contrib.auth.models import User

@shared_task
def send_newsletter(subject, message):
    users = User.objects.filter(is_active=True)
    count = 0
    for user in users:
        if user.email:
            send_mail(
                subject,
                message,
                'newsporta1700@gmail.com',
                [user.email],
                fail_silently=False,
            )
            count += 1
    return f"отправлено {count} писем"