import logging
import smtplib
from email.message import EmailMessage

from app.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


class EmailService:

    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM or settings.SMTP_USER

    def send_invite_email(self, to_email: str, name: str, invite_url: str):
        subject = "Set Up Your Reimbursement System Account"
        body = (
            f"Hello {name},\n\n"
            "Your account has been created on the Reimbursement Management System.\n\n"
            "Please click the link below to set your password and activate your account:\n\n"
            f"{invite_url}\n\n"
            "This link will expire in 24 hours.\n\n"
            "If you did not expect this email, please ignore it."
        )
        self._send(to_email, subject, body)

    def send_otp_email(self, to_email: str, name: str, otp: str):
        subject = "Your Login Verification Code"
        body = (
            f"Hello {name},\n\n"
            f"Your verification code is: {otp}\n\n"
            "This code will expire in 5 minutes.\n\n"
            "If you did not attempt to log in, please secure your account immediately."
        )
        self._send(to_email, subject, body)

    def send_status_notification(self, to_email: str, name: str, expense_title: str, status: str):
        subject = f"Expense {status}: {expense_title}"
        body = f"Hello {name},\n\nYour expense '{expense_title}' has been {status}."
        self._send(to_email, subject, body)

    def _send(self, to_email: str, subject: str, body: str):
        if not self.smtp_user or not self.smtp_password:
            raise RuntimeError("SMTP credentials are not configured")

        msg = EmailMessage()
        msg["From"] = self.from_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.set_content(body)

        try:
            if self.smtp_port == 465:
                with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port) as smtp:
                    smtp.login(self.smtp_user, self.smtp_password)
                    smtp.send_message(msg)
            else:
                with smtplib.SMTP(self.smtp_host, self.smtp_port) as smtp:
                    smtp.ehlo()
                    smtp.starttls()
                    smtp.ehlo()
                    smtp.login(self.smtp_user, self.smtp_password)
                    smtp.send_message(msg)
        except Exception:
            logger.exception("Failed to send email to %s", to_email)
            raise
