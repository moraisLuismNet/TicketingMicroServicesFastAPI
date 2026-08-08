import asyncio
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import httpx

from src.core.config.settings import settings

logger = logging.getLogger(__name__)


class EmailClient:
    BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"

    def __init__(self):
        self.api_key = settings.BREVO_API_KEY
        self.from_email = settings.BREVO_SENDER_EMAIL
        self.from_name = settings.BREVO_SENDER_NAME or "Ticketing System"
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.smtp_from_email = settings.SMTP_SENDER_EMAIL or settings.BREVO_SENDER_EMAIL
        self.smtp_from_name = settings.SMTP_SENDER_NAME or settings.BREVO_SENDER_NAME

    async def send(self, to: list, subject: str, html_content: str) -> None:
        if not self.api_key:
            logger.warning("BREVO_API_KEY not found. Skipping email.")
            return

        try:
            await self._send_via_api(to, subject, html_content)
            logger.info("Email sent via Brevo API to %s", to)
        except Exception as api_error:
            logger.warning(
                "Brevo API failed (%s). Falling back to SMTP relay.",
                api_error,
            )
            await self._send_via_smtp(to, subject, html_content)

    async def _send_via_api(self, to: list, subject: str, html_content: str) -> None:
        payload = {
            "sender": {"name": self.from_name, "email": self.from_email},
            "to": to,
            "subject": subject,
            "htmlContent": html_content,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.BREVO_API_URL,
                json=payload,
                headers={"api-key": self.api_key},
            )
            if response.status_code < 200 or response.status_code >= 300:
                logger.error("Brevo API error: %s", response.text)
                raise Exception(f"Brevo API returned status {response.status_code}")

    async def _send_via_smtp(self, to: list, subject: str, html_content: str) -> None:
        if not self.smtp_user or not self.smtp_password:
            logger.warning(
                "SMTP credentials not configured. Skipping SMTP fallback."
            )
            raise Exception("SMTP credentials not configured")

        await asyncio.to_thread(
            self._send_via_smtp_sync, to, subject, html_content
        )
        logger.info("Email sent via SMTP relay to %s", to)

    def _send_via_smtp_sync(
        self, to: list, subject: str, html_content: str
    ) -> None:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{self.smtp_from_name} <{self.smtp_from_email}>"
        msg["To"] = ", ".join(item["email"] for item in to)
        msg.attach(MIMEText(html_content, "html"))

        with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(self.smtp_user, self.smtp_password)
            server.sendmail(
                self.smtp_from_email,
                [item["email"] for item in to],
                msg.as_string(),
            )
