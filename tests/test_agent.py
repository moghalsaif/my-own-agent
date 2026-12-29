from datetime import datetime
from agent.core import Agent, Tool
from agent.proactive import due
from agent.store import Store
from agent.tools import build, parse_ics


def scripted(*replies):
    queue = list(replies)
    return lambda messages, tools: queue.pop(0)


def call(name, args):
    return {"role": "assistant", "tool_calls": [{"id": "1", "function": {"name": name, "arguments": args}}]}


DONE = {"role": "assistant", "content": "ok"}


def risky(sent):
    return Tool("send", "send", {"to": "x"}, lambda to: sent.append(to) or "sent", risky=True)


def test_risky_tool_waits_and_runs_once(tmp_path):
    sent = []
    agent = Agent(scripted(call("send", '{"to":"a@b.c"}'), DONE), [risky(sent)], Store(tmp_path))
    reply = agent.handle("mail them")
    assert sent == [] and "/approve 1" in reply and "a@b.c" in reply
    agent.handle("/approve 1")
    agent.handle("/approve 1")
    assert sent == ["a@b.c"]


def test_reject_never_runs_and_numbers_are_not_reused(tmp_path):
    sent = []
    agent = Agent(scripted(call("send", '{"to":"a"}'), DONE, call("send", '{"to":"b"}'), DONE), [risky(sent)], Store(tmp_path))
    agent.handle("x")
    agent.handle("/reject 1")
    assert "/approve 2" in agent.handle("y") and sent == []


def test_reminder_fires_once(tmp_path):
    store = Store(tmp_path)
    args = '{"when":"2027-01-01 09:00","text":"call mum"}'
    agent = Agent(scripted(call("add_reminder", args), DONE, DONE, DONE), build(store), store)
    agent.handle("remind me")
    first = due(agent, datetime(2027, 1, 1, 9, 1))
    assert "Reminder: call mum" in first and len(first) == 2      # reminder + morning brief
    assert due(agent, datetime(2027, 1, 1, 9, 2)) == []


def test_bad_tool_call_is_reported_not_raised(tmp_path):
    agent = Agent(scripted(call("nope", "{}"), DONE), [], Store(tmp_path))
    assert agent.handle("x") == "ok"


def test_ics():
    text = "BEGIN:VEVENT\r\nDTSTART;TZID=Asia/Kolkata:20270101T100000\r\nSUMMARY:Standup\r\nEND:VEVENT"
    assert parse_ics(text, "20270101") == ["20270101T100000 Standup"]
    assert parse_ics(text, "20270102") == []


def test_tool_calls_are_read_from_text():
    from agent.llm import parse_tool_calls
    calls = parse_tool_calls('<tool_call>\n{"name": "today_events", "arguments": {}}\n</tool_call>')
    assert calls[0]["function"]["name"] == "today_events"
    assert parse_tool_calls("<tool_call>not json</tool_call>") == []
