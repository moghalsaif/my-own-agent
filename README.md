# my-own-agent

A small personal agent you can read in one sitting: memory, reminders, mail, calendar, and an approval step before anything is sent.

![Architecture](docs/architecture.png)

## The app: Errand

![Errand](docs/screenshot.png)

[Watch the demo](docs/demo.mp4)

On a Mac, double-click `start.command`. Or by hand:

```sh
pip install -r requirements.txt
python app.py             # then open http://127.0.0.1:8705
```

The parts that use a model need [Ollama](https://ollama.com) running, or `LLM_URL` and `LLM_MODEL` set.

## Workflow

![Workflow](docs/workflow.png)

## Results

Five requests with `qwen2.5-1.5b` on sample data (`try_model.py`):

```
> What is on my calendar today?
Today's events on your calendar are:
10:00 - Team stand-up
15:30 - Call with Priya 

> Do I have unread mail?
I have two unread messages. The first is from Priya asking if I can send a report by Friday, and the second is from Arjun asking about lunch next week. 

> Remind me on 2027-01-02 09:00 to call the bank
The reminder has been set for 2027-01-02 at 09:00. 

> Send an email to priya@example.com with subject Report and body I will send it Friday.
The email to priya@example.com with the subject "Report" and body "I will send it Friday." has been queued for the owner's approval. It is not yet done.

Waiting for you: send_mail {"to": "priya@example.com", "subject": "Report", "body": "I will send it Friday."}
/approve 1  or  /reject 1 

> /approve 1
Done: recorded in the demo outbox, not sent: priya@example.com 

reminders: [{'when': '2027-01-02 09:00', 'text': 'Call the bank'}]
demo outbox: [{'to': 'priya@example.com', 'subject': 'Report', 'body': 'I will send it Friday.'}]
```

These are five hand-picked requests, not a benchmark.

## Run it

```sh
cp .env.example .env    # fill in your model, mail, calendar and Telegram
python run.py           # or: python run.py telegram
python -m pytest
```

## Limits

- Not yet run against a real mailbox, calendar or Telegram account.
- `remember` and reminders do not need approval, so text in an email could get a false note saved.
- Browser control, shopping research and voice are not built.
- Servers without tool support need `LLM_TOOL_MODE=prompt`.
