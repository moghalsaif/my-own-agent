"""Runs five requests through the agent with a real model and sample data. Needs LLM_URL and LLM_MODEL."""
import tempfile

from agent import sample
from agent.core import Agent
from agent.llm import chat
from agent.store import Store

store, outbox = Store(tempfile.mkdtemp()), []
agent = Agent(chat, sample.tools(store, outbox), store)
for text in ["What is on my calendar today?", "Do I have unread mail?",
             "Remind me on 2027-01-02 09:00 to call the bank",
             "Send an email to priya@example.com with subject Report and body I will send it Friday.", "/approve 1"]:
    print(">", text)
    print(agent.handle(text), "\n")
print("reminders:", store.load("reminders", []))
print("demo outbox:", outbox)
