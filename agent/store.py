"""All state is plain files you can read and edit."""
import json
from datetime import datetime
from pathlib import Path


class Store:
    def __init__(self, root="state"):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def load(self, name, default):
        p = self.root / f"{name}.json"
        return json.loads(p.read_text()) if p.exists() else default

    def save(self, name, value):
        tmp = self.root / f"{name}.tmp"
        tmp.write_text(json.dumps(value, indent=2))
        tmp.replace(self.root / f"{name}.json")

    def memory(self):
        p = self.root / "memory.md"
        return p.read_text() if p.exists() else ""

    def remember(self, fact):
        with (self.root / "memory.md").open("a") as f:
            f.write(f"- {' '.join(fact.split())}\n")

    def log(self, event, **data):
        with (self.root / "actions.jsonl").open("a") as f:
            f.write(json.dumps({"at": datetime.now().isoformat(timespec="seconds"), "event": event, **data}) + "\n")
