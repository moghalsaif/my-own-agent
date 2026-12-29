"""A made-up inbox and calendar for trying the agent without connecting anything. Nothing is sent."""
from .tools import build

MAIL = ("2 matching messages:\n"
        "Priya <priya@example.com> | Can you send the report by Friday? | Mon\n"
        "Arjun <arjun@example.com> | Lunch next week? | Sun")
EVENTS = "10:00 Team stand-up\n15:30 Call with Priya"


def tools(store, outbox):
    """The real tool definitions with the mail and calendar parts swapped out."""
    fake = {"unread_mail": lambda: MAIL, "unanswered_mail": lambda: MAIL, "today_events": lambda: EVENTS,
            "send_mail": lambda to, subject, body: outbox.append({"to": to, "subject": subject, "body": body}) or
            f"recorded in the demo outbox, not sent: {to}"}
    out = build(store)
    for t in out:
        t.run = fake.get(t.name, t.run)
    return out
