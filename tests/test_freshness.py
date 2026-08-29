from datetime import datetime, timezone, timedelta
from src.crawler.freshness import parse_published_date, is_fresh_24h

def test_relative_hours():
    now = datetime(2026, 8, 29, 10, tzinfo=timezone.utc)
    dt = parse_published_date("2 hours ago", now)
    assert dt == now - timedelta(hours=2)
    assert is_fresh_24h(dt, now)

def test_old_record():
    now = datetime(2026, 8, 29, 10, tzinfo=timezone.utc)
    assert not is_fresh_24h(now - timedelta(hours=25), now)
