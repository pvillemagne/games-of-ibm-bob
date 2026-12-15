import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@gamesofibmbob.fr")
SENDER_NAME = os.getenv("SENDER_NAME", "Games of IBM Bob")


def send_download_notification(
    requester_name: str,
    requester_email: str,
    company: str,
    video_title: str,
) -> None:
    """
    Envoie un e-mail de notification à l'admin lorsqu'un téléchargement est demandé.
    Cette fonction est appelée en tâche de fond (BackgroundTasks FastAPI).
    Si la configuration SMTP est incomplète, l'erreur est silencieuse (log uniquement).
    """
    if not SMTP_USER or not SMTP_PASSWORD:
        print(f"[NOTIFICATION] Téléchargement de '{video_title}' par {requester_name} ({requester_email}) — {company}")
        return

    subject = f"[Games of IBM Bob] Nouveau téléchargement : {video_title}"
    body_html = f"""
    <html><body style="font-family: Arial, sans-serif; color: #333;">
        <div style="max-width:600px; margin:auto; border:1px solid #ddd; border-radius:8px; padding:24px;">
            <h2 style="color:#8b0000;">🎬 Nouveau téléchargement</h2>
            <table style="width:100%; border-collapse:collapse;">
                <tr><td style="padding:8px; font-weight:bold;">Vidéo</td><td style="padding:8px;">{video_title}</td></tr>
                <tr style="background:#f9f9f9;"><td style="padding:8px; font-weight:bold;">Nom</td><td style="padding:8px;">{requester_name}</td></tr>
                <tr><td style="padding:8px; font-weight:bold;">E-mail</td><td style="padding:8px;"><a href="mailto:{requester_email}">{requester_email}</a></td></tr>
                <tr style="background:#f9f9f9;"><td style="padding:8px; font-weight:bold;">Société</td><td style="padding:8px;">{company}</td></tr>
            </table>
            <p style="margin-top:16px; color:#666; font-size:12px;">
                Cet e-mail est généré automatiquement par la plateforme Games of IBM Bob.
            </p>
        </div>
    </body></html>
    """

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{SENDER_NAME} <{SMTP_USER}>"
        msg["To"] = ADMIN_EMAIL
        msg.attach(MIMEText(body_html, "html"))

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_USER, [ADMIN_EMAIL], msg.as_string())
    except Exception as e:
        print(f"[EMAIL ERROR] Impossible d'envoyer la notification : {e}")
