"""Pages that describe the old product stay reachable but out of search and out of the footer."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
HIDDEN = ("docs", "limits", "changelog", "sample")


def test_hidden_pages_are_noindex_and_out_of_the_sitemap():
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for page in HIDDEN:
        raw = (ROOT / page / "index.html").read_text(encoding="utf-8")
        assert 'name="robots" content="noindex"' in raw, page
        assert f"https://actaseal.com/{page}/" not in sitemap, page


def test_no_footer_links_to_docs_or_limits():
    for path in ROOT.rglob("*.html"):
        if ".git" in path.parts or "tests" in path.parts:
            continue
        raw = path.read_text(encoding="utf-8")
        assert '<li><a href="/docs/">Docs</a></li>' not in raw, path
        assert '<li><a href="/limits/">What ActaSeal is not</a></li>' not in raw, path
