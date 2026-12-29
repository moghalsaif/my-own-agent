"""What the agent says without being asked: due reminders and one morning brief a day."""
from datetime import datetime

BRIEF = ("Write my morning brief from today's calendar, unread mail and unanswered mail. "
         "Only what needs me today, in under 8 lines. Do not take any action.")


def due(agent, now=None, brief_at="08:00"):
    now = now or datetime.now()
    stamp = now.strftime("%Y-%m-%d %H:%M")
    out = []
    items = agent.store.load("reminders", [])
    later = [r for r in items if r["when"] > stamp]
    out += [f"Reminder: {r['text']}" for r in items if r["when"] <= stamp]
    if len(later) != len(items):
        agent.store.save("reminders", later)
    if now.strftime("%H:%M") >= brief_at and agent.store.load("briefed", "") != stamp[:10]:
        agent.store.save("briefed", stamp[:10])
        out.append(agent.ask(BRIEF))
    return out
