from pathlib import Path

from pomodux.store import Session, Store


def test_store_roundtrip(tmp_path: Path):
    store = Store(home=tmp_path)
    assert store.load() == []

    s1 = Session(task="write tests", minutes=25, started_at=Session.now_iso())
    store.append(s1)

    loaded = store.load()
    assert len(loaded) == 1
    assert loaded[0].task == "write tests"
    assert loaded[0].minutes == 25
    assert loaded[0].completed is True
    assert loaded[0].kind == "focus"


def test_store_persists_multiple_sessions(tmp_path: Path):
    store = Store(home=tmp_path)
    for i in range(3):
        store.append(Session(task=f"task-{i}", minutes=10, started_at=Session.now_iso()))

    loaded = store.load()
    assert len(loaded) == 3
    assert [s.task for s in loaded] == ["task-0", "task-1", "task-2"]


def test_store_creates_home_dir(tmp_path: Path):
    home = tmp_path / "nested" / "dir"
    store = Store(home=home)
    store.append(Session(task="x", minutes=5, started_at=Session.now_iso()))
    assert home.exists()
    assert (home / "sessions.json").exists()
