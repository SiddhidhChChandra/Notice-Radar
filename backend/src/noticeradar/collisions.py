"""Deterministic countdowns, priorities and collision warnings. No AI involved."""
from datetime import date, datetime, time, timedelta

WINDOW = timedelta(hours=48)
_WEIGHT = {"examinations": 3, "scholarships": 3, "internships": 2, "academics": 2, "clubs": 1, "events": 1}


def due_at(d: dict, now: datetime) -> datetime:
    """A deadline without a time is treated as the end of that day."""
    at = time.fromisoformat(d["due_time"]) if d["due_time"] else time(23, 59)
    return datetime.combine(date.fromisoformat(d["due_date"]), at, tzinfo=now.tzinfo)


def annotate(d: dict, category: str, now: datetime) -> dict:
    due = due_at(d, now)
    hours = (due - now).total_seconds() / 3600
    urgency = 4 if hours <= 24 else 3 if hours <= 72 else 2 if hours <= 168 else 1
    score = urgency * 2 + _WEIGHT[category]
    return {
        **d,
        "category": category,
        "hours_left": round(hours, 1),
        "days_left": (due.date() - now.date()).days,
        "overdue": hours < 0 and not d["done"],
        "priority": "high" if score >= 9 else "medium" if score >= 6 else "low",
    }


def find_collisions(items: list[dict], now: datetime) -> list[dict]:
    """Group open, upcoming deadlines that fall within 48 hours of each other."""
    open_items = sorted((i for i in items if not i["done"] and due_at(i, now) >= now),
                        key=lambda i: due_at(i, now))
    groups, covered = [], -1
    for start, first in enumerate(open_items):
        end = start
        while end + 1 < len(open_items) and due_at(open_items[end + 1], now) - due_at(first, now) <= WINDOW:
            end += 1
        if end > start and end > covered:  # skip groups already contained in an earlier one
            members = open_items[start:end + 1]
            groups.append({
                "severity": "high" if len(members) >= 3 else "medium",
                "from": members[0]["due_date"],
                "to": members[-1]["due_date"],
                "ids": [m["id"] for m in members],
            })
            covered = end
    return groups
