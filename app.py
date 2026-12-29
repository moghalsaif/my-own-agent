"""Errand: the screen for this project.  python app.py  then open http://127.0.0.1:8705

This screen uses the made-up inbox and calendar in agent/sample.py. Nothing is ever sent."""
import json
import tempfile
from functools import lru_cache
from pathlib import Path

from webui import LOCK, need_model, serve
from agent import sample
from agent.core import Agent
from agent.llm import chat
from agent.store import Store

STATE = Path(tempfile.mkdtemp(prefix="errand-"))
OUTBOX = []


@lru_cache(None)
def agent():
    store = Store(STATE)
    return Agent(chat, sample.tools(store, OUTBOX), store)


def state(_, reply=""):
    a = agent()
    log = STATE / "actions.jsonl"
    return {"reply": reply, "pending": a.store.load("pending", {}), "outbox": OUTBOX,
            "reminders": a.store.load("reminders", []), "memory": a.store.memory(), "calendar": sample.EVENTS.splitlines(),
            "mail": sample.MAIL.splitlines()[1:],
            "log": [json.loads(x) for x in log.read_text().splitlines()][-7:] if log.exists() else []}


def send(q):
    text = str(q["text"])[:2000].strip()
    if not text:
        raise ValueError("Type a message first.")
    if not text.startswith("/"):
        need_model()
    with LOCK:
        return state(None, agent().handle(text))


if __name__ == "__main__":
    serve(8705, state, send)
