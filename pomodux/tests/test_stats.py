from datetime import datetime, timedelta, timezone

from pomodux.stats import by_day, current_streak, top_tasks, totals
from pomodux.store import Session


def iso(dt: datetime) -> str:
    return dt.isoformat(timespec="seconds")


def test_totals_counts_only_completed_focus_and_break():
    now = datetime.now(timezone.utc)
    sessions = [
        Session(task="a", minutes=25, started_at=iso(now), completed=True, kind="focus"),
        Session(task="b", minutes=25, started_at=iso(now), completed=False, kind="focus"),
        Session(task="rest", minutes=5, started_at=iso(now), completed=True, kind="break"),
    ]
    t = totals(sessions)
    assert t.focus_minutes == 25
    assert t.focus_sessions == 1
    assert t.break_minutes == 5


def test_top_tasks_sorted_desc():
    now = iso(datetime.now(timezone.utc))
    sessions = [
        Session(task="a", minutes=10, started_at=now),
        Session(task="a", minutes=15, started_at=now),
        Session(task="b", minutes=40, started_at=now),
    ]
    top = top_tasks(sessions)
    assert top[0] == ("b", 40)
    assert top[1] == ("a", 25)


def test_by_day_buckets_correctly():
    d1 = datetime(2024, 1, 1, 10, tzinfo=timezone.utc)
    d2 = datetime(2024, 1, 2, 10, tzinfo=timezone.utc)
    sessions = [
        Session(task="a", minutes=25, started_at=iso(d1)),
        Session(task="a", minutes=25, started_at=iso(d1)),
        Session(task="a", minutes=10, started_at=iso(d2)),
    ]
    buckets = by_day(sessions)
    assert buckets["2024-01-01"].focus_minutes == 50
    assert buckets["2024-01-01"].focus_sessions == 2
    assert buckets["2024-01-02"].focus_minutes == 10


def test_current_streak_counts_consecutive_days_including_today():
    today = datetime.now()
    sessions = [
        Session(task="a", minutes=25, started_at=iso(today.replace(tzinfo=timezone.utc))),
        Session(
            task="a",
            minutes=25,
            started_at=iso((today - timedelta(days=1)).replace(tzinfo=timezone.utc)),
        ),
    ]
    assert current_streak(sessions) == 2


def test_current_streak_zero_when_no_sessions():
    assert current_streak([]) == 0
