from src.clients.email_client import EmailClient


class EmailService:
    def __init__(self):
        self.client = EmailClient()

    async def send_direct(self, to: str, name: str, subject: str, html: str) -> None:
        await self.client.send([{"email": to, "name": name}], subject, html)
