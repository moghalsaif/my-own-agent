"""python run.py            chat in the terminal
python run.py telegram   chat on Telegram, with reminders and the morning brief"""
import json, os, sys, time, urllib.request
from pathlib import Path
from agent.core import Agent
from agent.llm import chat
from agent.proactive import due
from agent.store import Store
from agent.tools import build


def load_env():
    if Path(".env").exists():
        for line in Path(".env").read_text().splitlines():
            line = line.split("#")[0].strip()
            if "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def tg(method, **params):
    url = f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{method}"
    req = urllib.request.Request(url, json.dumps(params).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["result"]


def telegram(agent):
    owner, offset = int(os.environ["TELEGRAM_OWNER_ID"]), agent.store.load("offset", 0)
    while True:
        try:
            for text in due(agent, brief_at=os.environ.get("BRIEF_AT") or "08:00"):
                tg("sendMessage", chat_id=owner, text=text[:4000])
            for u in tg("getUpdates", offset=offset, timeout=30):
                offset = u["update_id"] + 1
                agent.store.save("offset", offset)
                msg = u.get("message", {})
                if msg.get("chat", {}).get("id") == owner and msg.get("text"):
                    tg("sendMessage", chat_id=owner, text=(agent.handle(msg["text"]) or "(no reply)")[:4000])
        except Exception as e:
            print("error:", type(e).__name__)   # never print URLs: they hold the token
            time.sleep(10)


if __name__ == "__main__":
    load_env()
    store = Store()
    agent = Agent(chat, build(store), store)
    if sys.argv[1:] == ["telegram"]:
        telegram(agent)
    while True:
        print(agent.handle(input("> ")))
