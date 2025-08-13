# app/tools/google_auth.py
import os
from app.config import settings
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

SCOPES = [
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/gmail.send",
    # Add more later (e.g., gmail.metadata) and this will re-consent automatically
]

def get_creds() -> Credentials:
    token_path = settings.GOOGLE_TOKEN_PATH
    creds = None

    if os.path.exists(token_path):
        # Load existing token (may have fewer scopes)
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    def needs_escalation(c: Credentials | None) -> bool:
        if not c or not getattr(c, "scopes", None):
            return True
        have = set(c.scopes or [])
        need = set(SCOPES)
        return not need.issubset(have)

    # If token missing, expired (without refresh), or lacks required scopes → run full flow
    if not creds or needs_escalation(creds) or not creds.valid:
        if creds and (creds.expired and creds.refresh_token) and not needs_escalation(creds):
            # can refresh without re-consent
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, "w", encoding="utf-8") as f:
            f.write(creds.to_json())

    # Optional: log what we actually got
    print("Google scopes now:", getattr(creds, "scopes", None))
    return creds
