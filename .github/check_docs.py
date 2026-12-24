"""Check the documentation's links and the redirects from its old addresses.

Usage:
    python .github/check_docs.py links docs
    python .github/check_docs.py redirects docs/_build/html
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

# Pages that were published as <name>.html and now live at <name>/.
MOVED_PAGES = ["tax-programs", "benefit-programs", "developer-guide"]

CODE = re.compile(r"^(```|~~~).*?^\1|`[^`\n]+`", re.MULTILINE | re.DOTALL)
INLINE_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)")
LINK_DEFINITION = re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)", re.MULTILINE)


def check_links(docs):
    """Every relative .md link in docs/*.md must point to a file that exists."""
    pages = sorted(docs.glob("*.md"))
    if not pages:
        return [f"No .md files found in {docs}"]
    problems = []
    for page in pages:
        text = CODE.sub("", page.read_text(encoding="utf-8"))
        for link in INLINE_LINK.findall(text) + LINK_DEFINITION.findall(text):
            url = urlsplit(link)
            if url.scheme or url.netloc or not url.path.endswith(".md"):
                continue
            if url.path.startswith("/"):
                continue
            if not (page.parent / unquote(url.path)).is_file():
                problems.append(f"{page} links to {link}, which does not exist")
    return problems


class RedirectParser(HTMLParser):
    """Collect the three ways a redirect page names its new address."""

    def __init__(self):
        super().__init__()
        self.refresh = []
        self.canonical = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and (attrs.get("http-equiv") or "").lower() == "refresh":
            self.refresh.append(attrs.get("content"))
        elif tag == "link" and attrs.get("rel") == "canonical":
            self.canonical.append(attrs.get("href"))
        elif tag == "a":
            self.links.append(attrs.get("href"))


def check_redirects(html):
    """Every old address must lead to a page that the build made.

    The redirect for <name>.html is a folder with that name. As a plain file,
    GitHub Pages would also serve it for /<name>, the address that the site's own
    menu and search links use, in place of its redirect to /<name>/.
    """
    problems = []
    for file in sorted(html.rglob("*.html")):
        if file.is_file() and file.with_suffix("").is_dir():
            problems.append(f"{file} is a file beside the folder {file.stem}/")
    for name in MOVED_PAGES:
        address = f"/policyengine-au/{name}/"
        if not (html / name / "index.html").is_file():
            problems.append(f"{address} has no page: {html / name}/index.html")
        old = html / f"{name}.html" / "index.html"
        if not old.is_file():
            problems.append(f"{old} does not exist")
            continue
        parser = RedirectParser()
        parser.feed(old.read_text(encoding="utf-8"))
        if parser.refresh != [f"0; url={address}"]:
            problems.append(f"{old} does not redirect to {address}")
        if parser.canonical != [f"https://policyengine.github.io{address}"]:
            problems.append(f"{old} has no canonical link to {address}")
        if parser.links != [address]:
            problems.append(f"{old} has no plain link to {address}")
    return problems


CHECKS = {"links": check_links, "redirects": check_redirects}


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in CHECKS:
        sys.exit(__doc__)
    found = CHECKS[sys.argv[1]](Path(sys.argv[2]))
    for problem in found:
        print(f"::error::{problem}")
    if found:
        sys.exit(1)
    print(f"The {sys.argv[1]} check passed.")
