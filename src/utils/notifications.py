# src/utils/notifications.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

class NotificationService:
    """Gère les notifications email et WhatsApp"""
    
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
    
    def send_email_alert(self, to_email: str, livraison_id: str, 
                         retard_minutes: int, cause: str, new_eta: str) -> bool:
        """Envoie un email d'alerte au client"""
        
        subject = f"[ALERTE] Livraison {livraison_id} - Retard de {retard_minutes} minutes"
        
        body = f"""
Bonjour,

Nous vous informons que la livraison {livraison_id} accusera un retard de {retard_minutes} minutes.

Cause: {cause}
Nouvelle heure d'arrivée estimée: {new_eta}

Nous nous excusons pour ce désagrément.

Cordialement,
Service Transport
"""
        
        return self._send_email(to_email, subject, body)
    
    def send_email_incident_chauffeur(self, chauffeur_email: str, 
                                       incident: dict, livraison_id: str) -> bool:
        """Envoie un email au chauffeur pour l'informer d'un incident"""
        
        subject = f"[INFO] Incident détecté sur votre trajet {livraison_id}"
        
        body = f"""
Bonjour,

Un incident a été détecté sur votre itinéraire:

Type: {incident.get('type', 'Inconnu')}
Lieu: {incident.get('location', 'Non spécifié')}
Description: {incident.get('description', '')}
Retard estimé: {incident.get('delay_minutes', 0)} minutes

Ralentissez et soyez prudent.
Un itinéraire alternatif vous sera proposé si nécessaire.

Cordialement,
Supervision Transport
"""
        
        return self._send_email(chauffeur_email, subject, body)
    
    def _send_email(self, to_email: str, subject: str, body: str) -> bool:
        """Envoi d'email via SMTP"""
        try:
            if not self.smtp_user or not self.smtp_password:
                print("⚠️ Email non configuré. Ajoutez SMTP_USER et SMTP_PASSWORD dans .env")
                return False
            
            msg = MIMEMultipart()
            msg['From'] = self.smtp_user
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            
            print(f"✅ Email envoyé à {to_email}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur envoi email: {e}")
            return False


# Test
if __name__ == "__main__":
    notif = NotificationService()
    notif.send_email_alert(
        to_email="test@example.com",
        livraison_id="LIV-001",
        retard_minutes=25,
        cause="Bouchon sur A6",
        new_eta="14h35"
    )