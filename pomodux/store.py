"""Persistence layer for pomodux sessions.

Sessions are stored as a flat JSON list on disk so the tool has zero
external dependencies and the data file stays human-inspectable.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Optional


def default_home() -> Path:
    """Resolve the pomodux data directory.

    Honors POMODUX_HOME so tests (and curious users) can sandbox the
    store instead of touching the real ~/.pomodux directory.
    """
    override = os.environ.get("POMODUX_HOME")
    if override:
        return Path(override)
    return Path.home() / ".pomodux"


@dataclass
class Session:
    task: str
    minutes: int
    started_at: str
    completed: bool = True
    kind: str = "focus"  # "focus" or "break"

    @staticmethod
    def now_iso() -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Session":
        return cls(
            task=data["task"],
            minutes=data["minutes"],
            started_at=data["started_at"],
            completed=data.get("completed", True),
            kind=data.get("kind", "focus"),
        )


class Store:
    """Loads/saves the session list from a JSON file."""

    def __init__(self, home: Optional[Path] = None):
        self.home = home or default_home()
        self.path = self.home / "sessions.json"

    def _ensure_home(self) -> None:
        self.home.mkdir(parents=True, exist_ok=True)

    def load(self) -> List[Session]:
        if not self.path.exists():
            return []
        raw = json.loads(self.path.read_text() or "[]")
        return [Session.from_dict(item) for item in raw]

    def save(self, sessions: Iterable[Session]) -> None:
        self._ensure_home()
        data = [s.to_dict() for s in sessions]
        self.path.write_text(json.dumps(data, indent=2, ensure_ascii=False))

    def append(self, session: Session) -> None:
        sessions = self.load()
        sessions.append(session)
        self.save(sessions)
