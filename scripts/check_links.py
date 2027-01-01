"""Fail-closed link checker for actaseal-site.

Walks every .html file under the repo root. For each <a href> / <link href> /
<img src>:
  - a fragment-only link (#id) must resolve to an element with that id
    somewhere in the same page.
  - an internal link (starts with "/" or is relative, no scheme) must resolve
    to a real file on disk once directory-index and #fragment rules are
    applied.
  - an external link (http:// or https://, or mailto:) must appear in
    ALLOWED_EXTERNAL below, verbatim or as a mailto: prefix. Anything else
    fails closed -- an unrecognised external host is a bug, not something to
    silently allow.

Exits non-zero and prints every violation if any link fails: an unmatched
case is a failure, not a skip.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

ALLOWED_EXTERNAL_PREFIXES = (
    "https://www.livelaw.in/pdf_upload/",
    # /refund-audit/ only; disclosed on legal/privacy.html (tests/test_site_claims_are_true.py)
    "https://cdn.jsdelivr.net",  # preconnect only; audit.js fetches the runtime itself
    # sources cited by notes/ecommerce-rules-accepted-refunds.html and notes/gst-credit-notes-30-november.html
    "https://www.taxclue.in/blog/rule-4-8-11-consumer-protection-e-commerce-rules-2020-",
    "https://www.storyboard18.com/how-it-works/consumer-affairs-dept-facilitates-rs-45-cr-refunds-",
    "https://taxinformation.cbic.gov.in/content/html/tax_repository/gst/acts/2017_CGST_act/",
    "https://community.getswipe.in/t/why-are-b2c-credit-notes-not-displaying-on-cdnur-in-gstr1-report/",
    # Shopify's own help pages, cited by the three Shopify reserve/payout-hold notes
    "https://help.shopify.com/en/manual/payments/shopify-payments/reserves",
    "https://help.shopify.com/en/manual/payments/shopify-payments/account-holds",
    "https://help.shopify.com/en/manual/finance/shopify-balance/payouts/payout-accounts",
    "https://orcid.org/0009-0006-0583-6968",
    "https://github.com/actaseal",
    "https://www.linkedin.com/company/actaseal/",
    "https://x.com/actaseal",
    "https://xaviergoshi.substack.com/",
    "mailto:xavier@actaseal.com",
    "mailto:security@actaseal.com",
    "https://verify.actaseal.com",
    "https://cbom.actaseal.com",
    "https://github.com/actaseal/actaseal-verify",
    "https://github.com/ietf-wg-scitt/draft-ietf-scitt-architecture/issues/461",
    "https://github.com/ietf-wg-scitt/draft-ietf-scitt-architecture/issues/462",
    "https://github.com/ietf-wg-scitt/draft-ietf-scitt-architecture/pull/463",
    "https://datatracker.ietf.org/doc/draft-xg-payment-dispute-profile/",
    "https://doi.org/10.5281/zenodo.23309307",
    "https://doi.org/10.5281/zenodo.23610510",
    "https://doi.org/10.5281/zenodo.23486469",
    "https://pypi.org/project/actaseal-verify/",
    "https://github.com/legal-context-protocol/legal-context-protocol/pull/4",
    "https://github.com/shunhe-wang/agentic-resolution-interop/pull/22",
    "https://ddnews.gov.in/en/national-consumer-helpline-facilitates-over-rs-105-crore-in-refunds-to-consumers/",
    "https://taxguru.in/wp-content/uploads/2020/07/Consumer-Protection-E-Commerce-Rules-2020.pdf",
    "https://cajournal.icai.org/article-details/audit-trail-requirements-responsibilities",
    "https://taxguru.in/company-law/audit-trail-compliance-rule-3-1-rule-11-practitioners-guide.html",
    "https://www.agentguard.run/gate-a-refund",
    "https://dev.to/screwtape-ai/an-audit-trail-for-agent-payments-2kck",
    "https://dev.to/t49qnsx7qtkpanks/ai-agents-that-refund-in-conversation-2dil",
    "https://www.usefini.com/guides/best-ai-platforms-refund-return-audit-trail-automation-2026",
    "https://github.com/Laurent-Lemonnier/dps-scitt-decision-layer/tree/main/interop/one-chain",
    "https://github.com/Laurent-Lemonnier/dps-scitt-decision-layer/commit/0f9ade4",
    "https://pcaobus.org/oversight/standards/auditing-standards/",
    "https://pcaobus.org/oversight/enforcement/",
    "https://pcaobus.org/news-events/news-releases/",
    "https://www.medianama.com/2026/09/223-npci-ai-agents-upi-payments/",
    "https://www.medianama.com/2026/10/223-cert-in-ai-agents-unauthorised-access/",
    "https://leg.colorado.gov/bills/sb26-189",
    "https://www.seyfarth.com/news-insights/colorado-enacts-artificial-intelligence-replacement-law.html",
    "https://www.fsb.org/2026/10/sound-practices-for-responsible-adoption-of-artificial-intelligence-ai-final-report/",
    "https://www.lewissilkin.com/insights/2026/07/27/the-digital-omnibus-on-ai-enters-into-force-today-102nedo",
    "https://eur-lex.europa.eu/eli/reg/2024/1689/oj",
    "https://paymentexpert.com/2026/10/23/ai-agents-blocked-by-banks/",
    "https://www.americanbanker.com/news/banks-are-blocking-external-ai-agents-is-this-sustainable",
    "https://rbidocs.rbi.org.in/rdocs/notification/PDFs/NT230A919C5A725694DD78C1C3640B455C4E9.PDF",
    "https://cp24.com/news/money/2026/10/28/some-canadian-banks-blocking-personal-ai-agents-amid-security-concerns",
    "https://www.business-standard.com/industry/banking/rbi-asks-banks-to-assess-ai-risk-gaps-draw-action-plan-by-june-end-126060901145_1.html",
    "https://kpmg.com/in/en/insights/2026/06/rbi-advisory-on-ai-accelerated-cyber-threats-and-related-safeguards.html",
    "https://complexdiscovery.com/us-bank-regulators-ask-whether-lenders-can-stop-their-ai-agents/",
    "https://www.ansa.it/sito/notizie/economia/business_wire/2026/09/01/emvco-requests-feedback-on-framework-for-secure-interoperable-and-scalable-card_d1aa8cc6-6678-4d51-9daf-a56be16355bb.html",
    "https://github.com/actaseal/x402-acceptance-check-cold",
    "https://pcaobus.org/Standards/QandA/SAPA-14-improper-alteration-audit-documentation.pdf",
    "https://www.law.cornell.edu/uscode/text/18/1519",
    "https://www.govinfo.gov/content/pkg/USCOURTS-mdd-1_24-cv-00662/",
    "mailto:sales@actaseal.com",
    # canonical URLs and "Ask an AI about this page" links (scripts/add_ask_ai.py)
    "https://actaseal.com/notes/",
    "https://actaseal.com/price/",
    "https://actaseal.com/agent-orders/",
    "https://actaseal.com/reserve-rescue/",
    "https://chatgpt.com/?q=Read%20https%3A%2F%2Factaseal.com%2Fnotes%2F",
    "https://claude.ai/new?q=Read%20https%3A%2F%2Factaseal.com%2Fnotes%2F",
    "https://www.perplexity.ai/search?q=Read%20https%3A%2F%2Factaseal.com%2Fnotes%2F",
)

HREF_RE = re.compile(r'''(?:href|src)=["']([^"'#][^"']*|#[^"']*)["']''')
ID_RE = re.compile(r'''\bid=["']([^"']+)["']''')


def find_html_files() -> list[Path]:
    # playground/ holds private, password-locked pages, not part of the public site
    return sorted(p for p in REPO_ROOT.rglob("*.html") if "playground" not in p.relative_to(REPO_ROOT).parts)


def resolve_internal(link: str, source: Path) -> bool:
    """Resolve a same-repo link (no scheme) to a file on disk."""
    path_part = link.split("#", 1)[0].split("?", 1)[0]
    if not path_part:
        return True  # pure fragment, checked separately
    if path_part.startswith("/"):
        candidate = REPO_ROOT / path_part.lstrip("/")
    else:
        candidate = (source.parent / path_part).resolve()
    if candidate.is_dir():
        candidate = candidate / "index.html"
    if candidate.suffix == "" and not candidate.exists():
        # directory-style link with no trailing slash, e.g. "/docs"
        alt = candidate / "index.html"
        if alt.exists():
            return True
    return candidate.exists()


def check_file(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    ids_in_page = set(ID_RE.findall(text))
    errors = []
    for link in HREF_RE.findall(text):
        if link.startswith("#"):
            frag = link[1:]
            if frag and frag not in ids_in_page:
                errors.append(f"{path}: broken same-page fragment #{frag}")
            continue
        if link.startswith("mailto:"):
            if not any(link.startswith(p) for p in ALLOWED_EXTERNAL_PREFIXES):
                errors.append(f"{path}: mailto link not in allowlist: {link}")
            continue
        if link.startswith("http://") or link.startswith("https://"):
            if not any(link.startswith(p) for p in ALLOWED_EXTERNAL_PREFIXES):
                errors.append(f"{path}: external link not in allowlist: {link}")
            continue
        if not resolve_internal(link, path):
            errors.append(f"{path}: dead internal link: {link}")
    return errors


def main() -> int:
    all_errors: list[str] = []
    for html_file in find_html_files():
        all_errors.extend(check_file(html_file))
    if all_errors:
        print(f"{len(all_errors)} link error(s):", file=sys.stderr)
        for err in all_errors:
            print(f"  {err}", file=sys.stderr)
        return 1
    print(f"OK -- checked {len(find_html_files())} HTML file(s), all links resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
