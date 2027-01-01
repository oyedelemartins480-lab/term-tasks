"""Understand 'tomorrow', 'fri' and '+3d'."""
from __future__ import annotations

from datetime import date, timedelta

DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def parse_due(text: str, today: date) -> date:
    t = text.lower()
    if t in ("today", "tod"):
        return today
    if t in ("tomorrow", "tom"):
        return today + timedelta(days=1)
    if t[:3] in DAYS and t in (t[:3], {"mon": "monday", "tue": "tuesday", "wed": "wednesday", "thu": "thursday",
                                       "fri": "friday", "sat": "saturday", "sun": "sunday"}[t[:3]]):
        ahead = (DAYS.index(t[:3]) - today.weekday()) % 7
        return today + timedelta(days=ahead or 7)  # "fri" said on a Friday means next week
    if t.startswith("+") and t[1:-1].isdigit() and t[-1] in "dw":
        try:
            return today + timedelta(days=int(t[1:-1]) * (7 if t[-1] == "w" else 1))
        except OverflowError:
            raise ValueError(f"'{text}' is too far in the future") from None
    try:
        return date.fromisoformat(t)
    except ValueError:
        raise ValueError(f"can't read '{text}' as a date; try today, fri, +3d or 2026-12-25") from None


def describe(due: date, today: date) -> str:
    days = (due - today).days
    if days < 0:
        return f"{-days}d overdue"
    if days < 2:
        return ("today", "tomorrow")[days]
    return due.strftime("%a") if days < 7 else due.strftime("%d %b").lstrip("0")
