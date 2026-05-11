from celery_app import celery_app
import smtplib
from email.mime.text import MIMEText
from config.settings import settings

@celery_app.task
def send_email_notification(to_email: str, subject: str, message: str):
    msg = MIMEText(message)
    msg['Subject'] = subject
    msg['From'] = settings.smtp_user
    msg['To'] = to_email

    try:
        server = smtplib.SMTP(settings.smtp_server, settings.smtp_port)
        server.starttls()
        server.login(settings.smtp_user, settings.smtp_password)
        server.sendmail(settings.smtp_user, to_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False