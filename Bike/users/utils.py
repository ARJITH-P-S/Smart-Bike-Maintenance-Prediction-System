# ------------------------------- EMAIL ALERT -----------------------------------------

from django.core.mail import send_mail
from django.conf import settings
from datetime import date, timedelta
from .models import BikeInfo

def send_service_reminder_emails():
    today = date.today()
    bikes = BikeInfo.objects.filter(last_service_date__isnull=False)

    for bike in bikes:
        service_due_date = bike.last_service_date + timedelta(days=bike.service_interval_days)
        if service_due_date == today:
            subject = "Bike Service Reminder 🚲"
            message = f"""
Hello {bike.user.username},

Your bike ({bike.bike_model}) is due for service today.

Last Service Date: {bike.last_service_date}
Service Interval: {bike.service_interval_days} days

Please schedule your service to keep your bike in good condition.

Regards,
Bike Service Tracker
"""
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [bike.email],
                fail_silently=False,
            )

