from pathlib import Path

from pomodux.cli import main
from pomodux.store import Store


def run(monkeypatch, tmp_path, argv):
    monkeypatch.setenv("POMODUX_HOME", str(tmp_path))
    return main(argv)


def test_log_command_records_session(monkeypatch, tmp_path, capsys):
    code = run(monkeypatch, tmp_path, ["log", "write docs", "-m", "30"])
    assert code == 0
    out = capsys.readouterr().out
    assert "logged 30m of 'write docs'" in out

    store = Store(home=tmp_path)
    sessions = store.load()
    assert len(sessions) == 1
    assert sessions[0].task == "write docs"
    assert sessions[0].minutes == 30
    assert sessions[0].kind == "focus"


def test_log_break_command(monkeypatch, tmp_path, capsys):
    run(monkeypatch, tmp_path, ["log", "coffee", "-m", "5", "--break"])
    store = Store(home=tmp_path)
    sessions = store.load()
    assert sessions[0].kind == "break"


def test_stats_with_no_sessions(monkeypatch, tmp_path, capsys):
    code = run(monkeypatch, tmp_path, ["stats"])
    assert code == 0
    out = capsys.readouterr().out
    assert "no sessions recorded yet" in out


def test_stats_after_logging(monkeypatch, tmp_path, capsys):
    run(monkeypatch, tmp_path, ["log", "deep work", "-m", "25"])
    capsys.readouterr()
    code = run(monkeypatch, tmp_path, ["stats"])
    assert code == 0
    out = capsys.readouterr().out
    assert "Total focus time" in out
    assert "deep work" in out


def test_history_command(monkeypatch, tmp_path, capsys):
    run(monkeypatch, tmp_path, ["log", "task one", "-m", "15"])
    capsys.readouterr()
    code = run(monkeypatch, tmp_path, ["history"])
    assert code == 0
    out = capsys.readouterr().out
    assert "task one" in out
    assert "15m" in out


def test_start_command_with_quiet_and_fast_tick(monkeypatch, tmp_path, capsys):
    # tick_seconds equal to minutes*60 collapses the countdown to one sleep
    code = run(
        monkeypatch,
        tmp_path,
        ["start", "quick task", "-m", "0", "-q", "--tick-seconds", "1"],
    )
    assert code == 0
    store = Store(home=tmp_path)
    sessions = store.load()
    assert len(sessions) == 1
    assert sessions[0].task == "quick task"
    assert sessions[0].completed is True
