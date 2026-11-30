"""2026-11-30: leads with the Shopify payout-hold appeal; the refund check is second.
The homepage is written for a spender: one headline, one outcome, two ways forward, nothing about how the
product is built, and nothing that belongs to a standards audience.

One phrase carries product words because it is the name of an action: the nav entry "Verify a receipt". Everything else on the page keeps the buyer vocabulary.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
HEADLINE = "Shopify Payments is holding your money. Here is how to ask for it back."
NAV = ["Payout on hold?", "Check refunds", "Price", "Security", "Write to us"]
NAV_HREFS = ["/reserve-rescue/", "/refund-audit/", "/price/", "/security/", "mailto:sales@actaseal.com"]
ALLOWED_PHRASES = ("Verify a receipt",)
BUYER_ZONE_BANNED = ("receipt", "signed", "verif", "ledger", "offline", "policy version", "gateway", "tamper",
                     "hash", "ed25519", "docker", "self-hosted", "air-gapped", "open-source", "apache", "api key")
HEADER_PAGES = ["index.html", "as1215/index.html", "changelog/index.html", "docs/index.html", "legal/dpa.html",
                "legal/privacy.html", "legal/subprocessors.html", "legal/terms.html", "trust/index.html"]


def raw() -> str:
    return PAGE.read_text(encoding="utf-8")


def text(fragment: str) -> str:
    fragment = re.sub(r"<(script|style)\b.*?</\1>", " ", fragment, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def test_the_headline_is_the_agreed_wording_and_the_only_h1():
    assert [text(h) for h in re.findall(r"<h1\b[^>]*>(.*?)</h1>", raw(), flags=re.S)] == [HEADLINE]
    assert "Shopify Payments is holding your money" in html.unescape(re.search(r"<title>(.*?)</title>", raw(), flags=re.S).group(1))


def test_there_is_no_banner_and_no_deadline_on_the_homepage():
    low = raw().lower()
    assert "top-banner" not in low and "pcaob" not in low and "qc 1000" not in low and "verifier live" not in low


def test_one_primary_and_one_secondary_call_in_the_first_section():
    hero = re.search(r'<section id="what"[^>]*>.*?</section>', raw(), flags=re.S).group(0)
    primary = re.search(r'<a class="cta-line" href="/reserve-rescue/">\s*Write my appeal\s*</a>', hero)
    secondary = re.search(r'<a class="cta-secondary" href="/refund-audit/">\s*Check my refunds instead\s*</a>', hero)
    assert primary and secondary
    assert hero.index("Write my appeal") < hero.index("Check my refunds instead")
    assert len(re.findall(r'class="cta-line"', raw())) == 1


def test_the_sample_letter_is_marked_made_up_and_matches_the_tool():
    hero = re.search(r'<section id="what"[^>]*>.*?</section>', raw(), flags=re.S).group(0)
    assert "made-up store" in hero
    tool = (ROOT / "reserve-rescue" / "index.html").read_text(encoding="utf-8")
    flat_hero = re.sub(r"\s+", " ", html.unescape(hero))
    for line in ("Subject: Request to release held funds", "Hello Shopify Payments team,",
                 "Our record for the last 90 days:", "We are asking for:",
                 "2. If a full release is not possible, a written schedule for a partial or staged release."):
        assert line in tool, line
        assert line in flat_hero, line
    # the sample numbers follow the tool's own rounding: toFixed(2) for the rate, toFixed(1) for tracking
    assert "(cb / orders * 100).toFixed(2)" in tool and "(tracked / orders * 100).toFixed(1)" in tool
    assert f"{3 / 742 * 100:.2f}" == "0.40" and f"{731 / 742 * 100:.1f}" == "98.5"
    assert "0.40 percent" in flat_hero and "(98.5 percent)" in flat_hero
    assert ("Attached: our orders for the period with tracking numbers, delivery confirmations, the list of "
            "disputes with their outcomes and our refund policy as shown at checkout.") in flat_hero


def test_nav_is_product_verify_pilot_security_contact_on_every_page_with_a_header():
    for page in HEADER_PAGES:
        src = (ROOT / page).read_text(encoding="utf-8")
        nav = re.search(r'<nav class="site-nav">.*?</nav>', src, flags=re.S).group(0)
        assert [text(a) for a in re.findall(r"<a\b[^>]*>(.*?)</a>", nav, flags=re.S)] == NAV, page
        assert re.findall(r'<a href="([^"]+)"', nav) == NAV_HREFS, page


def test_the_homepage_uses_the_buyer_vocabulary():
    body = text(re.search(r"<main\b.*?</main>", raw(), flags=re.S).group(0)) + " " + text(re.search(r"<footer.*?</footer>", raw(), flags=re.S).group(0))
    for phrase in ALLOWED_PHRASES:
        body = body.replace(phrase, "")
    low = body.lower()
    for word in BUYER_ZONE_BANNED:
        assert word not in low, f"the homepage says {word!r}"


def test_audit_archives_cbom_and_the_agent_door_are_off_the_homepage_main_and_in_the_footer():
    main = text(re.search(r"<main\b.*?</main>", raw(), flags=re.S).group(0))
    for word in ("AS 1215", "CBOM", "llms.txt", "You are an agent", "legal hold", "PCAOB"):
        assert word not in main, word
    foot = re.search(r"<footer.*?</footer>", raw(), flags=re.S).group(0)
    for href in ("/as1215/", "https://cbom.actaseal.com", "/standards/", "/llms.txt", "/.well-known/ai-catalog.json", "/pilot/", "/security/"):
        assert f'href="{href}"' in foot, href


def test_no_strategy_roadmap_price_or_customer_language():
    low = text(raw()).lower()
    for phrase in ("roadmap", "wedge", "segment", "go-to-market", "coming soon", "planned", "pricing", "per month", "tier",
                   "our customers", "design partner", "founding"):
        assert phrase not in low, phrase


def test_the_homepage_runs_no_script_and_prints_no_regulation_dates():
    assert "<script" not in re.sub(r'<script type="application/ld\+json">.*?</script>', "", raw(), flags=re.S).lower()
    assert not re.search(r"\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4}\b", text(raw()))


def test_the_homepage_says_who_it_is_for_and_links_the_reserve_answers():
    main = re.search(r"<main\b.*?</main>", raw(), flags=re.S).group(0)
    assert "For D2C and e-commerce brands, quick commerce and fintechs" in text(main)
    qs = re.search(r'<section id="questions">.*?</section>', main, flags=re.S).group(0)
    for note in ("shopify-payments-reserve-120-days", "shopify-payouts-on-hold-while-we-review-your-account",
                 "shopify-reserve-expired-funds-not-received"):
        href = f"/notes/{note}.html"
        assert f'href="{href}"' in qs and (ROOT / href.lstrip("/")).is_file(), note


def test_the_nav_shows_no_count_or_badge():
    """A red count reads as unread notifications a static site cannot know about."""
    for page in HEADER_PAGES:
        nav = re.search(r'<nav class="site-nav">.*?</nav>', (ROOT / page).read_text(encoding="utf-8"), flags=re.S).group(0)
        assert "nav-count" not in nav and "nav-new" not in nav, page


def test_refund_teams_still_reach_the_check_and_the_audit():
    sec = re.search(r'<section id="refunds">.*?</section>', raw(), flags=re.S).group(0)
    assert 'href="/refund-audit/"' in sec and 'href="/refunds/"' in sec


def test_the_homepage_does_not_lead_with_banks_and_has_a_door_for_agent_builders():
    hero = re.search(r'<section id="what"[^>]*>.*?</section>', raw(), flags=re.S).group(0)
    assert "banks" not in text(hero).lower()
    builders = re.search(r'<section id="builders">.*?</section>', raw(), flags=re.S).group(0)
    assert "mailto:sales@actaseal.com" in builders and 'href="/pilot/"' in builders


def test_no_ai_template_phrasing_on_the_homepage():
    """The old page read as machine-written: "So ..." benefit lines, "X, not Y" contrasts, icon cards."""
    main = text(re.search(r"<main\b.*?</main>", raw(), flags=re.S).group(0))
    assert "step-outcome" not in raw() and "step-icon" not in raw()
    assert not re.search(r"\bSo (a|when|your)\b", main)
    assert not re.search(r", not [a-z]+( [a-z]+)?\.", main)
