"""No page sends people to a booking calendar. Contact is a mail link."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_no_page_links_to_a_booking_calendar():
    for path in ROOT.rglob("*.html"):
        if ".git" in path.parts or "tests" in path.parts:
            continue
        assert "cal.com" not in path.read_text(encoding="utf-8"), path
