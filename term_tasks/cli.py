"""Command line entry point.

    t                         show open tasks
    t add Read chapter 4 @csc201 due:fri !
    t done 3
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import date, timedelta
from pathlib import Path

from .dates import describe, parse_due
from .store import Store

BOLD, DIM, RED, YELLOW, CYAN, GREEN = "1", "2", "31", "33", "36", "32"


def paint(text: str, *codes: str) -> str:
    if not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
        return text
    return f"\033[{';'.join(codes)}m{text}\033[0m"


def parse_words(words: list[str], today: date) -> dict:
    """Pull @tag, due:when and a lone ! out of the sentence; the rest is the title."""
    task: dict = {"title": [], "tag": None, "due": None, "urgent": False}
    for w in " ".join(words).split():
        if w.startswith("@") and len(w) > 1:
            task["tag"] = w[1:].lower()
        elif w.startswith("due:") and len(w) > 4:
            task["due"] = parse_due(w[4:], today)
        elif w == "!":
            task["urgent"] = True
        else:
            task["title"].append(w)
    task["title"] = " ".join(task["title"])
    if not task["title"]:
        raise ValueError("a task needs some words")
    return task


def show(store: Store, tag: str | None, today: date) -> None:
    tasks = store.open(tag)
    if not tasks:
        print("Nothing to do. Go outside.")
        return
    width = max(len(t.title) for t in tasks)
    for t in tasks:
        when = describe(t.due, today) if t.due else ""
        tone = RED if t.due and t.due < today else YELLOW if t.due == today else DIM
        print(f"{t.id:>3} {paint('!', BOLD, RED) if t.urgent else ' '} {t.title:<{width}}  "
              f"{paint(f'{when:<12}', tone)}{paint('@' + t.tag, CYAN) if t.tag else ''}".rstrip())
    late = sum(1 for t in tasks if t.due and t.due < today)
    done = len(store.finished(today))
    print(f"\n{len(tasks)} open" + (f", {late} overdue" if late else "") + (f", {done} done today" if done else ""))


def main(argv: list[str] | None = None, today: date | None = None) -> int:
    today = today or date.today()
    ap = argparse.ArgumentParser(prog="t", description="A task list for your terminal.")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("add", help="add a task"); p.add_argument("words", nargs="+")
    p = sub.add_parser("ls", help="list open tasks"); p.add_argument("tag", nargs="?")
    for name, text in (("done", "finish tasks"), ("undo", "reopen tasks"), ("rm", "delete tasks")):
        p = sub.add_parser(name, help=text); p.add_argument("ids", nargs="+", type=int)
    sub.add_parser("week", help="what you finished in the last 7 days")
    sub.add_parser("clear", help="forget finished tasks")
    a = ap.parse_args(argv)

    store = Store(os.environ.get("TERM_TASKS_DB") or Path.home() / ".term-tasks.db")
    try:
        if a.cmd in (None, "ls"):
            show(store, a.tag.lstrip("@").lower() if a.cmd and a.tag else None, today)
        elif a.cmd == "add":
            task = parse_words(a.words, today)
            print(f"Added {store.add(**task)}: {task['title']}")
        elif a.cmd == "week":
            tasks = store.finished(today - timedelta(days=6))
            for t in sorted(tasks, key=lambda t: t.done_on):
                print(f"{t.done_on:%a}  {t.title}")
            print(f"{len(tasks)} finished this week")
        elif a.cmd == "clear":
            print(f"Cleared {store.clear_finished()} finished task(s).")
        else:
            for i in a.ids:
                if a.cmd == "rm":
                    print(f"Deleted: {store.remove(i).title}")
                else:
                    task = store.set_done(i, today if a.cmd == "done" else None)
                    print(f"{'Done' if a.cmd == 'done' else 'Reopened'}: {task.title}")
    except KeyError as err:
        print(f"t: there is no task {err}", file=sys.stderr)
        return 1
    except ValueError as err:
        print(f"t: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
