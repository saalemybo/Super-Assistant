from app.tools import calendar_tool, notify_tool
from app.config import settings
from datetime import datetime

def _fmt_time(s: str | None) -> str:
    if not s: return ""
    try:
        if "T" not in s:  # all-day
            return "All day"
        dt = datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone()
        # Windows-friendly 12h format (no %-I)
        return dt.strftime("%I:%M %p").lstrip("0")
    except Exception:
        return s

def build_brief_html(date_iso: str) -> str:
    events = calendar_tool.list_events(date_iso, tz=settings.DEFAULT_TZ)
    rows = []
    for ev in events:
        start = ev.get("start", {})
        end = ev.get("end", {})
        s = start.get("dateTime") or start.get("date")
        e = end.get("dateTime") or end.get("date")
        title = ev.get("summary", "(no title)")
        loc = ev.get("location", "")
        time_str = f"{_fmt_time(s)} – {_fmt_time(e)}" if "T" in (s or "") else "All day"
        loc_str = f" · {loc}" if loc else ""
        rows.append(f"<tr><td style='white-space:nowrap'>{time_str}</td><td><b>{title}</b>{loc_str}</td></tr>")
    if not rows:
        rows.append("<tr><td colspan='2'>No events today 🎉</td></tr>")

    return f"""
    <div style="font-family: system-ui, Segoe UI, Arial; line-height:1.4">
      <h2>Daily Brief — {date_iso}</h2>
      <table cellpadding="6" cellspacing="0" border="0">{''.join(rows)}</table>
      <p style="color:#666;margin-top:16px">Sent by your Agent Planner.</p>
    </div>
    """

def send_daily_brief(date_iso: str) -> str:
    html = build_brief_html(date_iso)
    subject = f"Daily Brief — {date_iso}"
    return notify_tool.gmail_send(to=settings.USER_EMAIL, subject=subject, html=html)
