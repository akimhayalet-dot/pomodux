"""Command-line interface for pomodux."""

from __future__ import annotations

import argparse
import sys
import time
from typing import List, Optional

from . import __version__
from .stats import by_day, current_streak, top_tasks, totals
from .store import Session, Store


def _fmt_minutes(m: int) -> str:
    h, rem = divmod(m, 60)
    if h:
        return f"{h}h{rem:02d}m"
    return f"{rem}m"


def cmd_start(args: argparse.Namespace, store: Store) -> int:
    task = args.task
    minutes = args.minutes
    kind = "break" if args.break_ else "focus"
    label = "break" if kind == "break" else f"focus on '{task}'"
    print(f"pomodux: starting {minutes}m {label}. Ctrl+C to cancel.")

    started_at = Session.now_iso()
    total_seconds = minutes * 60
    completed = True
    try:
        remaining = total_seconds
        tick = args.tick_seconds
        while remaining > 0:
            if not args.quiet:
                mins, secs = divmod(remaining, 60)
                sys.stdout.write(f"\r  {mins:02d}:{secs:02d} remaining ")
                sys.stdout.flush()
            step = min(tick, remaining)
            time.sleep(step)
            remaining -= step
        if not args.quiet:
            print("\r  00:00 remaining ")
    except KeyboardInterrupt:
        completed = False
        print("\npomodux: cancelled early.")

    session = Session(task=task, minutes=minutes, started_at=started_at, completed=completed, kind=kind)
    store.append(session)

    if completed:
        print(f"pomodux: done! Logged {minutes}m of '{task}'." if kind == "focus" else f"pomodux: break over ({minutes}m).")
    else:
        print("pomodux: logged as incomplete (doesn't count toward streaks).")
    return 0


def cmd_log(args: argparse.Namespace, store: Store) -> int:
    """Manually record a session that already happened (no live timer)."""
    kind = "break" if args.break_ else "focus"
    session = Session(
        task=args.task,
        minutes=args.minutes,
        started_at=Session.now_iso(),
        completed=True,
        kind=kind,
    )
    store.append(session)
    print(f"pomodux: logged {args.minutes}m of '{args.task}' ({kind}).")
    return 0


def cmd_stats(args: argparse.Namespace, store: Store) -> int:
    sessions = store.load()
    if not sessions:
        print("pomodux: no sessions recorded yet. Run `pomodux start <task>` to begin.")
        return 0

    t = totals(sessions)
    streak = current_streak(sessions)
    print("pomodux stats")
    print("=============")
    print(f"Total focus time : {_fmt_minutes(t.focus_minutes)} across {t.focus_sessions} sessions")
    print(f"Total break time : {_fmt_minutes(t.break_minutes)}")
    print(f"Current streak   : {streak} day(s)")

    tasks = top_tasks(sessions, limit=args.top)
    if tasks:
        print("\nTop tasks:")
        for name, minutes in tasks:
            print(f"  - {name}: {_fmt_minutes(minutes)}")

    if args.daily:
        print("\nBy day:")
        for date, stat in sorted(by_day(sessions).items()):
            print(f"  {date}: {_fmt_minutes(stat.focus_minutes)} focus ({stat.focus_sessions} sessions)")
    return 0


def cmd_history(args: argparse.Namespace, store: Store) -> int:
    sessions = store.load()
    if not sessions:
        print("pomodux: no sessions recorded yet.")
        return 0
    for s in sessions[-args.limit :]:
        status = "ok" if s.completed else "cancelled"
        print(f"[{s.started_at}] ({s.kind}, {status}) {s.minutes}m - {s.task}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pomodux", description="A tiny, dependency-free Pomodoro + task tracker.")
    parser.add_argument("--version", action="version", version=f"pomodux {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_start = sub.add_parser("start", help="run a live focus/break timer and log it")
    p_start.add_argument("task", nargs="?", default="focus", help="what you're working on")
    p_start.add_argument("-m", "--minutes", type=int, default=25, help="duration in minutes (default: 25)")
    p_start.add_argument("--break", dest="break_", action="store_true", help="log this as a break, not focus time")
    p_start.add_argument("-q", "--quiet", action="store_true", help="don't print the live countdown")
    p_start.add_argument("--tick-seconds", type=int, default=1, help="internal: countdown tick size (tests use larger ticks)")
    p_start.set_defaults(func=cmd_start)

    p_log = sub.add_parser("log", help="record a session that already happened, no timer")
    p_log.add_argument("task", help="what you worked on")
    p_log.add_argument("-m", "--minutes", type=int, required=True, help="duration in minutes")
    p_log.add_argument("--break", dest="break_", action="store_true", help="log this as a break, not focus time")
    p_log.set_defaults(func=cmd_log)

    p_stats = sub.add_parser("stats", help="show aggregate stats")
    p_stats.add_argument("--top", type=int, default=5, help="how many top tasks to show")
    p_stats.add_argument("--daily", action="store_true", help="also break totals down by day")
    p_stats.set_defaults(func=cmd_stats)

    p_hist = sub.add_parser("history", help="show recent sessions")
    p_hist.add_argument("-n", "--limit", type=int, default=20, help="how many recent sessions to show")
    p_hist.set_defaults(func=cmd_history)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = Store()
    return args.func(args, store)


if __name__ == "__main__":
    sys.exit(main())
