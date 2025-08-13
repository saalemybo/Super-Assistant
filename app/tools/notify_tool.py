from googleapiclient.discovery import build
from app.tools.google_auth import get_creds
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import base64

def gmail_send(to: str, subject: str, html: str, plain: str | None = None) -> str:
    svc = build("gmail", "v1", credentials=get_creds())
    if plain is None:
        plain = "Your email client does not support HTML."

    msg = MIMEMultipart("alternative")
    msg["To"] = to
    msg["Subject"] = subject
    msg.attach(MIMEText(plain, "plain"))
    msg.attach(MIMEText(html, "html"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")
    sent = svc.users().messages().send(userId="me", body={"raw": raw}).execute()
    return sent.get("id","")
