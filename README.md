# pomodux 🍅

A tiny, dependency-free Pomodoro timer + task tracker for your terminal.

No accounts, no cloud sync, no telemetry — just a JSON file in `~/.pomodux/`
and a CLI you can script around.

## Why

Most Pomodoro apps want you to sign up, install an Electron app, or grant
notification permissions to something that could be 200 lines of Python.
`pomodux` is that 200 lines of Python.

## Install

```bash
git clone https://github.com/<you>/pomodux.git
cd pomodux
pip install -e .
```

Requires Python 3.9+. Zero runtime dependencies.

## Usage

Run a live 25-minute focus timer and log it automatically:

```bash
pomodux start "write the report"
```

Custom duration, quiet mode (no live countdown), or a break instead of focus:

```bash
pomodux start "deep work" -m 50
pomodux start --break -m 5
pomodux start "reading" -q          # no live countdown output
```

Already did the work and just want to log it without waiting?

```bash
pomodux log "wrote the report" -m 25
```

Check your stats:

```bash
pomodux stats
pomodux stats --daily --top 10
```

```
pomodux stats
=============
Total focus time : 2h15m across 5 sessions
Total break time : 25m
Current streak   : 3 day(s)

Top tasks:
  - write the report: 1h00m
  - deep work: 50m
  - reading: 25m
```

See recent history:

```bash
pomodux history -n 10
```

## Data location

Sessions are stored as a flat JSON list at `~/.pomodux/sessions.json`
(override with the `POMODUX_HOME` env var — also handy for tests). No
network calls, ever.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Design notes

- **No dependencies.** `argparse` + `dataclasses` + `json`, all stdlib.
- **Cancellable timers.** Ctrl+C during `start` logs the session as
  `completed: false` so it doesn't count toward streaks/stats, but you keep
  a record that you started something.
- **Streak logic** counts consecutive calendar days with at least one
  completed focus session, anchored to today (or yesterday if today has none
  yet — so your streak doesn't die at midnight before you've had coffee).

## License

MIT
