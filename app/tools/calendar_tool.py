# app/tools/calendar_tool.py
from typing import List, Dict, Any
from datetime import datetime, timezone
from googleapiclient.discovery import build
from app.tools.google_auth import get_creds  # <- shared creds

def _svc():
    return build("calendar", "v3", credentials=get_creds())

def list_events(date_iso: str, tz: str) -> List[Dict[str, Any]]:
    start = datetime.fromisoformat(f"{date_iso}T00:00:00").replace(tzinfo=timezone.utc).isoformat().replace("+00:00","Z")
    end   = datetime.fromisoformat(f"{date_iso}T23:59:59").replace(tzinfo=timezone.utc).isoformat().replace("+00:00","Z")
    events_result = _svc().events().list(
        calendarId="primary", timeMin=start, timeMax=end, singleEvents=True, orderBy="startTime"
    ).execute()
    return events_result.get("items", [])

def _rfc3339(dt_str: str) -> str:
    try:
        dt = datetime.fromisoformat(dt_str)
    except ValueError:
        return dt_str
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00","Z")

def create_event(title: str, start_iso: str, end_iso: str, description: str = "", location: str = "") -> str:
    body = {
        "summary": title,
        "description": description,
        "location": location,
        "start": {"dateTime": _rfc3339(start_iso)},
        "end":   {"dateTime": _rfc3339(end_iso)},
        "extendedProperties": {"private": {"source": "agent"}},
    }
    ev = _svc().events().insert(calendarId="primary", body=body).execute()
    return ev.get("id","")


def find_agent_event(title: str, start_iso: str, end_iso: str) -> bool:
    svc = _svc()
    events = svc.events().list(
        calendarId="primary",
        timeMin=start_iso,
        timeMax=end_iso,
        singleEvents=True,
        orderBy="startTime",
        q=title
    ).execute().get("items", [])
    for ev in events:
        src = (ev.get("extendedProperties", {})
                 .get("private", {})
                 .get("source"))
        if src == "agent" and ev.get("summary") == title:
            return True
    return False
