import asyncio
import smtplib

from email.message import EmailMessage
from email.utils import formataddr
from ssl import create_default_context

from backend.config.settings import settings


class EmailService:

    def __init__(self):
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.username = settings.SMTP_USERNAME
        self.password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM_EMAIL

    async def send_email(
        self,
        recipient: str,
        subject: str,
        body: str,
    ) -> None:

        if not recipient or not recipient.strip():
            raise ValueError("Recipient email is required.")

        if not subject or not subject.strip():
            raise ValueError("Email subject is required.")

        if not body or not body.strip():
            raise ValueError("Email body is required.")

        await asyncio.to_thread(
            self._send_email_sync,
            recipient.strip(),
            subject,
            body,
        )

    def _send_email_sync(
        self,
        recipient: str,
        subject: str,
        body: str,
    ) -> None:

        message = EmailMessage()

        message["From"] = formataddr(
            ("Diyorbek AI", self.from_email)
        )
        message["To"] = recipient
        message["Subject"] = subject

        message.set_content(body)

        context = create_default_context()

        try:
            if self.port == 465:

                with smtplib.SMTP_SSL(
                    self.host,
                    self.port,
                    context=context,
                    timeout=20,
                ) as server:

                    server.login(
                        self.username,
                        self.password,
                    )

                    server.send_message(message)

            else:

                with smtplib.SMTP(
                    self.host,
                    self.port,
                    timeout=20,
                ) as server:

                    server.ehlo()
                    server.starttls(context=context)
                    server.ehlo()

                    server.login(
                        self.username,
                        self.password,
                    )

                    server.send_message(message)

        except smtplib.SMTPException as error:
            raise RuntimeError(
                "Email yuborishda SMTP xatosi yuz berdi."
            ) from error

        except OSError as error:
            raise RuntimeError(
                "Email serveriga ulanish amalga oshmadi."
            ) from error