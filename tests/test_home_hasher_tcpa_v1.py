"""The short home page, the call record hasher and the hidden lawyer page (31 Dec 2026)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANNED = re.compile(
    r"court[- ]admissible|court[- ]ready|FRE 902|compliant|guarantee|Nock[- ]proof|"
    r"4 hours to 4 minutes|original device timestamp|[$₹€£]\s?\d",
    re.I,
)


def _read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def test_home_is_one_line_and_points_at_the_hasher_and_verifier():
    home = _read("index.html")
    assert len(re.findall(r"<h1\b", home)) == 1
    assert "the other side can challenge" in home and "Content-Security-Policy" in home and "connect-src 'none'" in home
    scripts = " ".join(re.findall(r"<script>(.*?)</script>", home, flags=re.S))
    for word in ("fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "EventSource"):
        assert word not in scripts, word
    assert 'href="/hasher/"' in home
    assert "https://pypi.org/project/actaseal-verify/" in home
    assert 'href="/verify/"' in home and "pip install" not in home


def test_lender_page_kept_at_nbfc():
    assert "Section 63(4)" in _read("nbfc/index.html")
    assert "https://actaseal.com/nbfc/" in _read("sitemap.xml")


def test_tcpa_page_is_hidden():
    raw = _read("tcpa/index.html")
    assert 'name="robots" content="noindex"' in raw
    assert "/tcpa/" not in _read("sitemap.xml")
    for p in ROOT.rglob("*.html"):
        # the home page links it on purpose (31 Dec 2026); it stays out of nav and sitemap
        if ".git" in p.parts or "tests" in p.parts or p.parts[-2:] == ("tcpa", "index.html") or p.as_posix().endswith("/index.html") and p.parent == ROOT:
            continue
        assert 'href="/tcpa/' not in p.read_text(encoding="utf-8"), p
    nav = re.search(r'<nav class="site-nav">(.*?)</nav>', _read("index.html"), flags=re.S).group(1)
    assert "/tcpa/" not in nav


def test_new_pages_make_no_banned_claims():
    for rel in ("index.html", "tcpa/index.html", "hasher/index.html"):
        text = re.sub(r"<(script|style)\b.*?</\1>", " ", _read(rel), flags=re.S)
        m = BANNED.search(text)
        assert not m, (rel, m.group(0) if m else "")


def test_hasher_page_blocks_network_and_has_no_network_code():
    raw = _read("hasher/index.html")
    assert "connect-src 'none'" in raw
    scripts = " ".join(re.findall(r"<script>(.*?)</script>", raw, flags=re.S))
    for word in ("fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "EventSource"):
        assert word not in scripts, word
    assert not re.search(r"https?://(?!www\.w3\.org)", scripts)


def test_sencor_line_is_only_where_it_was_agreed():
    # Darren Wright agreed to the line on /standards/ and in the verifier README (20 Dec 2026). Any other page: ask him first.
    for p in ROOT.rglob("*.html"):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith((".git/", "tests/")) or rel == "standards/index.html":
            continue
        assert "Sencor" not in p.read_text(encoding="utf-8"), rel


def test_nock_is_told_with_its_limit():
    # The files in Nock had hash values; the court said they did not cover the time before (opinion, page 26).
    for rel in ("index.html", "tcpa/index.html"):
        raw = re.sub(r"\s+", " ", _read(rel))
        assert "did have hash values" in raw and "the time before" in raw, rel
        assert "USCOURTS-mdd-1_24-cv-00662-8.pdf" in raw, rel


def test_verify_page_has_the_offline_steps():
    raw = _read("verify/index.html")
    assert "pip install actaseal-verify" in raw and "python -m verify packet" in raw
    assert "https://actaseal.com/verify/" in _read("sitemap.xml")


def test_stop_check_is_unlisted_and_offline():
    raw = _read("stop-check/index.html")
    assert 'name="robots" content="noindex"' in raw and "connect-src 'none'" in raw
    assert "/stop-check/" not in _read("sitemap.xml")
    for p in ROOT.rglob("*.html"):
        if ".git" in p.parts or "tests" in p.parts:
            continue
        assert 'href="/stop-check/' not in p.read_text(encoding="utf-8"), p


def test_verify_page_checks_in_the_browser_without_network():
    raw = _read("verify/index.html")
    assert "connect-src 'none'" in raw and "still needs actaseal-verify" in raw
    scripts = " ".join(re.findall(r"<script>(.*?)</script>", raw, flags=re.S))
    for word in ("fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "EventSource"):
        assert word not in scripts, word
