"""Keep the documentation's old .html addresses working.

The pages used to be published as <name>.html and now live at <name>/. Run this
after the HTML build and before the upload:
    python .github/write_docs_redirects.py docs/_build/html

Each redirect is <name>.html/index.html, a folder with the old name. As a plain
file <name>.html, GitHub Pages would also serve it for /<name>, the address that
the site's own menu and search links use.
"""

import sys
from pathlib import Path

SITE = "https://policyengine.github.io"
MOVED_PAGES = {
    "tax-programs": "Tax programs",
    "benefit-programs": "Benefit programs",
    "developer-guide": "Developer guide",
}

TEMPLATE = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>{title} - PolicyEngine Australia</title>
    <meta http-equiv="refresh" content="0; url={address}">
    <link rel="canonical" href="{site}{address}">
  </head>
  <body>
    <p>This page has moved to <a href="{address}">{title}</a>.</p>
  </body>
</html>
"""


def write_redirects(html):
    for name, title in MOVED_PAGES.items():
        address = f"/policyengine-au/{name}/"
        old = html / f"{name}.html" / "index.html"
        try:
            # Both lines raise FileExistsError for a file that the build made.
            old.parent.mkdir(exist_ok=True)
            with old.open("x", encoding="utf-8") as file:
                file.write(TEMPLATE.format(title=title, address=address, site=SITE))
        except FileExistsError:
            print(f"{old.parent} already exists, so it was left alone")
        else:
            print(f"{old} redirects to {address}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    write_redirects(Path(sys.argv[1]))
