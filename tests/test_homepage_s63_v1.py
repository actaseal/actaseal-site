"""Homepage for lenders: one pain (find the disputed recovery call), one offer with one price,
law facts labelled, no booking link, no AI-file links."""
import html, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / "nbfc" / "index.html").read_text(encoding="utf-8")


def text(s):
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def test_one_h1_about_the_disputed_call():
    h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", SRC, flags=re.S)
    assert len(h1) == 1 and "recovery call" in text(h1[0]).lower()


def test_law_section_labels_binding_law_and_cites_the_judgment():
    law = re.search(r'<section id="law">(.*?)</section>', SRC, flags=re.S).group(1)
    t = text(law)
    assert t.count("Binding law.") == 2
    assert "Section 63(4)" in t and "599 of 2026" in t and "22 May 2026" in t
    assert "not legal advice" in t


def test_no_old_wedge_or_call_booking_on_homepage():
    t = text(SRC).lower()
    for w in ["shopify", "payout", "refund audit", "cal.com", "20-min", "book a"]:
        assert w not in t and w not in SRC.lower(), w


def test_no_strategy_words_in_buyer_zone():
    t = text(SRC).lower()
    for w in ["gateway", "ledger entry", "cryptographic", "immutable", "verifier", "seal it", "our method"]:
        assert w not in t, w


def test_every_page_with_a_header_has_the_new_nav_and_no_ai_file_links_in_footer():
    for p in ROOT.rglob("*.html"):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("tests/", "scripts/", "playground/")):
            continue
        s = p.read_text(encoding="utf-8")
        if '<nav class="site-nav">' in s:
            nav = re.search(r'<nav class="site-nav">(.*?)</nav>', s, flags=re.S).group(1)
            assert "Payout" not in nav, rel
            # Price and the law section are lender (NBFC) pages: only their own pages link them in the nav.
            lender = rel in ("nbfc/index.html", "call-test/index.html", "price/index.html", "price/refunds.html")
            assert ("What the law asks" in nav) == lender and ("/price/" in nav) == lender, rel
        if '<footer class="site-foot">' in s:
            foot = re.search(r'<footer class="site-foot">(.*?)</footer>', s, flags=re.S).group(1)
            for w in ["llms.txt", "ai-catalog", "sitemap.xml", "Radar", "Price"]:
                assert w not in foot, (rel, w)


def test_off_wedge_pages_are_noindex_and_out_of_sitemap():
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    # The one note for lenders is meant to be found; every other note stays hidden.
    sm = sm.replace("https://actaseal.com/notes/rbi-recovery-call-records-nbfc.html", "")
    for d in ["reserve-rescue", "refund-audit", "refunds", "pilot", "agent-orders",
              "gst-credit-notes", "radar", "as1215", "notes", "trust"]:
        page = (ROOT / d / "index.html").read_text(encoding="utf-8")
        assert 'name="robots" content="noindex"' in page, d
        assert f"/{d}/" not in sm, d


def test_mobile_bar_points_at_the_free_test():
    bar = re.search(r'<div class="sticky-cta">(.*?)</div>', SRC, flags=re.S).group(1)
    assert 'href="/call-test/"' in bar


def test_part_b_signer_point_is_shown_as_open_not_as_binding_law():
    raw = (ROOT / "nbfc" / "index.html").read_text(encoding="utf-8")
    assert "It also held" not in raw
    assert "Still open." in raw and "no final ruling on this point" in raw
