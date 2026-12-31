"""One pain, one free test, one offer: the three pages must say the same thing."""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def text(rel):
    s = (ROOT / rel).read_text(encoding="utf-8")
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))


HOME, TEST, PRICE = "nbfc/index.html", "call-test/index.html", "price/index.html"


def test_the_offer_has_one_price_everywhere():
    for page in (HOME, TEST, PRICE):
        assert set(re.findall(r"\u20b9\d[\d,]*\d", text(page))) == {"\u20b94,999"}, page


def test_money_back_line_is_the_same_on_home_and_price():
    for page in (HOME, PRICE):
        assert "within 5 working days" in text(page) and "full fee back" in text(page), page


def test_samples_are_marked_as_made_up():
    for page in (HOME, PRICE):
        raw = (ROOT / page).read_text(encoding="utf-8")
        for fig in re.findall(r'<figure class="[^"]*result-sheet.*?</figure>', raw, flags=re.S):
            assert "made-up numbers" in fig, page
        assert 'result-sheet' in raw, page


def test_limits_are_told_before_paying():
    for page in (HOME, PRICE):
        t = text(page)
        assert "only as right as the answers your person gives" in t, page
        assert "not legal advice" in t, page


def test_home_leads_to_the_free_test_and_the_offer():
    raw = (ROOT / HOME).read_text(encoding="utf-8")
    assert 'href="/call-test/"' in raw and 'href="/price/"' in raw


def test_call_test_keeps_its_promise():
    raw = (ROOT / TEST).read_text(encoding="utf-8")
    assert len(re.findall(r'id="go\d"', raw)) == 3 and len(re.findall(r"<legend>", raw)) == 7
    for w in ("fetch(", "XMLHttpRequest", "sendBeacon", "localStorage", "document.cookie"):
        assert w not in raw, w


def test_old_refund_prices_stay_hidden():
    raw = (ROOT / "price/refunds.html").read_text(encoding="utf-8")
    assert 'name="robots" content="noindex"' in raw


def test_the_list_promises_one_mail_and_says_so_on_both_pages():
    for page in (TEST, PRICE):
        raw = (ROOT / page).read_text(encoding="utf-8")
        assert "subject=January%20list" in raw, page
        assert "second week of January" in text(page), page
