from __future__ import annotations
from datetime import datetime
import os, json
from typing import List, Dict, Any, Optional
from app.config import settings

from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]

def _get_creds() -> Credentials:
    token_path = settings.GOOGLE_TOKEN_PATH
    creds = None
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())  # type: ignore
        else:
            # Dev flow: place your OAuth client JSON as ./client_secret.json
            flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "w") as token:
            token.write(creds.to_json())
    return creds

def _svc():
    return build("calendar", "v3", credentials=_get_creds())

def list_events(date_iso: str, tz: str) -> List[Dict[str, Any]]:
    """Return events for the day [start, end)."""
    from datetime import datetime, timedelta
    svc = _svc()
    start = datetime.fromisoformat(f"{date_iso}T00:00:00")
    end = datetime.fromisoformat(f"{date_iso}T23:59:59")
    events_result = svc.events().list(
        calendarId="primary",
        timeMin=start.isoformat() + f"-07:00",  # naive dev: adjust to your tz offset if needed
        timeMax=end.isoformat() + f"-07:00",
        singleEvents=True,
        orderBy="startTime",
    ).execute()
    return events_result.get("items", [])

def create_event(title: str, start_iso: str, end_iso: str, description: str = "", location: str = "") -> str:
    svc = _svc()
    body = {
        "summary": title,
        "description": description,
        "location": location,
        "start": {"dateTime": start_iso},
        "end": {"dateTime": end_iso},
        "extendedProperties": {"private": {"source": "agent"}},
    }
    ev = svc.events().insert(calendarId="primary", body=body).execute()
    return ev.get("id")

def freebusy(date_iso: str, duration_min: int) -> List[Dict[str, str]]:
    """Very simple free window finder from existing events."""
    # For MVP, we’ll infer free windows client-side (planner) from list_events().
    # Stub kept for compatibility if you switch to Calendar FreeBusy API later.
    return []
