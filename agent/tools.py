"""Memory, reminders, mail and calendar. Standard library only."""
import email, imaplib, os, smtplib, urllib.request
from datetime import datetime, timedelta
from email.header import decode_header, make_header
from email.message import EmailMessage
from .core import Tool


def _mailbox():
    box = imaplib.IMAP4_SSL(os.environ["IMAP_HOST"])
    box.login(os.environ["MAIL_USER"], os.environ["MAIL_APP_PASSWORD"])
    box.select("INBOX", readonly=True)
    return box


def read_mail(criteria):
    box = _mailbox()
    try:
        since = (datetime.now() - timedelta(days=7)).strftime("%d-%b-%Y")
        ids = box.search(None, criteria, "SINCE", since)[1][0].split()[-15:]
        out = []
        for i in ids:
            raw = box.fetch(i, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")[1][0][1]
            msg = email.message_from_bytes(raw)
            out.append(" | ".join(str(make_header(decode_header(msg.get(h, "")))) for h in ("From", "Subject", "Date")))
        return (f"{len(out)} matching messages:\n" + "\n".join(out)) if out else "no matching mail"
    finally:
        box.logout()


def send_mail(to, subject, body):
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = os.environ["MAIL_USER"], to, subject
    msg.set_content(body)
    with smtplib.SMTP_SSL(os.environ["SMTP_HOST"]) as s:
        s.login(os.environ["MAIL_USER"], os.environ["MAIL_APP_PASSWORD"])
        s.send_message(msg)
    return f"sent to {to}"


def parse_ics(text, day):
    """Events starting on `day` (YYYYMMDD). Recurring events are not expanded."""
    out, ev = [], None
    for line in text.replace("\r\n ", "").splitlines():
        if line == "BEGIN:VEVENT":
            ev = {}
        elif line == "END:VEVENT" and ev is not None:
            if ev.get("DTSTART", "").startswith(day):
                out.append(f"{ev['DTSTART']} {ev.get('SUMMARY', '')}")
            ev = None
        elif ev is not None and ":" in line:
            key, value = line.split(":", 1)
            ev[key.split(";")[0]] = value
    return sorted(out)


def today_events():
    with urllib.request.urlopen(os.environ["CALENDAR_ICS_URL"], timeout=30) as r:
        events = parse_ics(r.read().decode(), datetime.now().strftime("%Y%m%d"))
    return "\n".join(events) or "no events found today (recurring events are not read)"


def build(store):
    def add_reminder(when, text):
        when = datetime.fromisoformat(when.strip()).strftime("%Y-%m-%d %H:%M")   # accepts 2027-01-02T09:00 too
        items = store.load("reminders", [])
        items.append({"when": when, "text": text})
        store.save("reminders", items)
        return f"reminder set for {when}"

    return [
        Tool("remember", "Save a lasting fact the owner told you", {"fact": "the fact"},
             lambda fact: store.remember(fact) or "saved"),
        Tool("add_reminder", "Set a reminder", {"when": "YYYY-MM-DD HH:MM, local time", "text": "what"}, add_reminder),
        Tool("unread_mail", "Unread mail from the last 7 days", {}, lambda: read_mail("UNSEEN")),
        Tool("unanswered_mail", "Mail from the last 7 days not replied to", {}, lambda: read_mail("UNANSWERED")),
        Tool("today_events", "Today's calendar", {}, today_events),
        Tool("send_mail", "Send an email", {"to": "address", "subject": "subject", "body": "text"}, send_mail, risky=True),
    ]
