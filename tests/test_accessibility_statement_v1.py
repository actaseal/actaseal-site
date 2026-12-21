"""The accessibility page is a plain statement about this site: no product screens, no audit file, no conformance claim."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "accessibility" / "index.html"


def test_page_names_no_product_screens_and_publishes_no_audit_file():
    html = PAGE.read_text(encoding="utf-8")
    assert not (ROOT / "accessibility" / "findings.json").exists()
    for gone in ("console", "ledger", "surfaces", "findings.json", "axe"):
        assert gone not in html, gone


def test_page_does_not_claim_conformance_and_carries_the_site_header():
    html = PAGE.read_text(encoding="utf-8")
    assert "not a claim that every page meets it" in html
    assert '<header class="site-head">' in html and '<footer class="site-foot">' in html
