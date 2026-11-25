from datetime import datetime, timezone


def utc_now_naive():
    """Return UTC now as naive datetime to match existing SQLite columns."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
