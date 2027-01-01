from datetime import date

import pytest

from term_tasks.cli import main, parse_words
from term_tasks.dates import describe, parse_due

WED = date(2026, 12, 16)


@pytest.fixture
def t(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TERM_TASKS_DB", str(tmp_path / "x" / "t.db"))

    def run(*args, today=WED):
        code = main(list(args), today=today)
        out = capsys.readouterr()
        return code, out.out + out.err
    return run


@pytest.mark.parametrize("text, day", [
    ("today", 16), ("tomorrow", 17), ("fri", 18), ("Friday", 18), ("wed", 23), ("mon", 21),
    ("+3d", 19), ("+1w", 23), ("2026-12-25", 25),
])
def test_due_dates(text, day):
    assert parse_due(text, WED) == date(2026, 12, day)


@pytest.mark.parametrize("text", ["frisbee", "monk", "+d", "32", ""])
def test_bad_due_dates(text):
    with pytest.raises(ValueError):
        parse_due(text, WED)


def test_describe():
    d = lambda n: describe(date(2026, 12, n), WED)
    assert [d(14), d(16), d(17), d(20), d(30)] == ["2d overdue", "today", "tomorrow", "Sun", "30 Dec"]


def test_words_become_a_task():
    assert parse_words(["Read", "ch 4", "@CSC201", "due:fri", "!"], WED) == {
        "title": "Read ch 4", "tag": "csc201", "due": date(2026, 12, 18), "urgent": True}
    assert parse_words(["email", "a@b.com", "Now!"], WED)["title"] == "email a@b.com Now!"


def test_full_flow_and_ordering(t):
    t("add", "no date")
    t("add", "later", "due:+5d")
    t("add", "soon", "due:today", "@home")
    t("add", "urgent", "!")
    out = t()[1]
    assert [out.index(w) for w in ("urgent", "soon", "later", "no date")] == sorted(
        out.index(w) for w in ("urgent", "soon", "later", "no date"))
    assert "later" not in t("ls", "@home")[1]
    t("done", "3", "4")
    assert "2 open, 2 done today" in t()[1]
    assert "2 finished" in t("week")[1]
    assert "Reopened: soon" in t("undo", "3")[1]
    t("clear")
    assert "Added 4" in t("add", "reuses the free number")[1]


def test_errors_are_friendly(t):
    assert t("done", "99") == (1, "t: there is no task 99\n")
    assert t("add", "@tag")[0] == 1
    assert "can't read" in t("add", "x", "due:someday")[1]
    assert "Nothing to do" in t()[1]


def test_absurdly_far_dates_are_refused_politely(t):
    code, out = t("add", "x", "due:+999999999d")
    assert code == 1 and "too far" in out
