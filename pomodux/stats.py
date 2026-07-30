"""Aggregate stats over recorded pomodux sessions."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List

from .store import Session


@dataclass
class DayStats:
    date: str
    focus_minutes: int
    focus_sessions: int
    break_minutes: int


def _date_key(iso_ts: str) -> str:
    return datetime.fromisoformat(iso_ts).date().isoformat()


def by_day(sessions: List[Session]) -> Dict[str, DayStats]:
    buckets: Dict[str, DayStats] = {}
    for s in sessions:
        if not s.completed:
            continue
        key = _date_key(s.started_at)
        if key not in buckets:
            buckets[key] = DayStats(date=key, focus_minutes=0, focus_sessions=0, break_minutes=0)
        bucket = buckets[key]
        if s.kind == "focus":
            bucket.focus_minutes += s.minutes
            bucket.focus_sessions += 1
        else:
            bucket.break_minutes += s.minutes
    return buckets


def totals(sessions: List[Session]) -> DayStats:
    total = DayStats(date="all-time", focus_minutes=0, focus_sessions=0, break_minutes=0)
    for s in sessions:
        if not s.completed:
            continue
        if s.kind == "focus":
            total.focus_minutes += s.minutes
            total.focus_sessions += 1
        else:
            total.break_minutes += s.minutes
    return total


def top_tasks(sessions: List[Session], limit: int = 5) -> List[tuple]:
    """Return [(task, total_focus_minutes), ...] sorted descending."""
    per_task: Dict[str, int] = defaultdict(int)
    for s in sessions:
        if s.completed and s.kind == "focus":
            per_task[s.task] += s.minutes
    return sorted(per_task.items(), key=lambda kv: kv[1], reverse=True)[:limit]


def current_streak(sessions: List[Session]) -> int:
    """Consecutive days (ending today or yesterday) with >=1 completed focus session."""
    days = {d for d, stat in by_day(sessions).items() if stat.focus_sessions > 0}
    if not days:
        return 0
    today = datetime.now().date()
    streak = 0
    cursor = today
    # allow the streak to still count if today has no session yet but yesterday does
    if cursor.isoformat() not in days:
        cursor = cursor.fromordinal(cursor.toordinal() - 1)
    while cursor.isoformat() in days:
        streak += 1
        cursor = cursor.fromordinal(cursor.toordinal() - 1)
    return streak
