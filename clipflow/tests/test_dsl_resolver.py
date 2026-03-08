import pytest
from datetime import datetime, timedelta


class TestDateTimeUtils:
    def test_parse_since_minutes(self):
        from clipflow.utils.datetime import parse_since
        result = parse_since("30m")
        assert result == timedelta(minutes=30)

    def test_parse_since_hours(self):
        from clipflow.utils.datetime import parse_since
        result = parse_since("2h")
        assert result == timedelta(hours=2)

    def test_parse_since_days(self):
        from clipflow.utils.datetime import parse_since
        result = parse_since("7d")
        assert result == timedelta(days=7)

    def test_parse_since_weeks(self):
        from clipflow.utils.datetime import parse_since
        result = parse_since("2w")
        assert result == timedelta(weeks=2)

    def test_parse_window_minutes(self):
        from clipflow.utils.datetime import parse_window
        result = parse_window("10min")
        assert result == 10

    def test_parse_window_hours(self):
        from clipflow.utils.datetime import parse_window
        result = parse_window("1h")
        assert result == 60

    def test_parse_window_default(self):
        from clipflow.utils.datetime import parse_window
        result = parse_window("invalid")
        assert result == 10
