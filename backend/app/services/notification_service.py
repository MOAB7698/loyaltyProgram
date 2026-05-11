from sqlalchemy.orm import Session
from app.models import Notification
import smtplib
from email.mime.text import MIMEText
from app.config import settings

class NotificationService:
    @staticmethod
    def send_email(to_email: str, subject: str, body: str):
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = settings.smtp_username
        msg['To'] = to_email

        server = smtplib.SMTP(settings.smtp_server, settings.smtp_port)
        server.starttls()
        server.login(settings.smtp_username, settings.smtp_password)
        server.sendmail(settings.smtp_username, to_email, msg.as_string())
        server.quit()

    @staticmethod
    def create_notification(db: Session, notification_data, tenant_id: int):
        db_notification = Notification(
            tenant_id=tenant_id,
            user_id=notification_data.user_id,
            customer_id=notification_data.customer_id,
            type=notification_data.type,
            message=notification_data.message
        )
        db.add(db_notification)
        db.commit()
        db.refresh(db_notification)
        return db_notification

    @staticmethod
    def send_notification(db: Session, notification_id: int):
        notification = db.query(Notification).filter(Notification.id == notification_id).first()
        if notification and notification.type == 'email':
            if notification.customer_id:
                customer_email = notification.customer.email
                NotificationService.send_email(customer_email, "Notification", notification.message)
            notification.status = 'sent'
            db.commit()