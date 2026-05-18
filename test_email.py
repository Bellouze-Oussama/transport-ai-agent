# test_email.py
from src.utils.notifications import NotificationService

notif = NotificationService()
notif.send_email_alert(
    to_email="bellouzeoussama249@gmail.com",
    livraison_id="LIV-001",
    retard_minutes=25,
    cause="Bouchon sur A6",
    new_eta="14h35"
)