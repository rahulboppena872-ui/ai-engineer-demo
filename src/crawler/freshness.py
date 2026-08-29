from datetime import datetime, timedelta, timezone
import re
from dateutil import parser as date_parser

RELATIVE = re.compile(
    r"^\s*(?P<n>\d+)\s*(?P<unit>minute|minutes|hour|hours|day|days)\s+ago\s*$",
    re.I,
)


def parse_published_date(value, now=None):
    if not value:
        return None
    now = now or datetime.now(timezone.utc)
    match = RELATIVE.match(value)
    if match:
        n = int(match.group("n"))
        unit = match.group("unit").lower()
        if unit.startswith("minute"):
            return now - timedelta(minutes=n)
        if unit.startswith("hour"):
            return now - timedelta(hours=n)
        return now - timedelta(days=n)
    try:
        dt = date_parser.parse(value)
    except (ValueError, TypeError, OverflowError):
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def is_fresh_24h(published, now=None):
    now = now or datetime.now(timezone.utc)
    if published.tzinfo is None:
        published = published.replace(tzinfo=timezone.utc)
    age = now - published.astimezone(timezone.utc)
    return timedelta(0) <= age <= timedelta(hours=24)
