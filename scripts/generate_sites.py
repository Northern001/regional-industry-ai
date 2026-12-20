#!/usr/bin/env python3
"""Generate crawlable multilingual static pages with a live inquiry form."""
from html import escape
import json
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.api import load_yaml  # noqa: E402


def generate():
    config = load_yaml("config/growth.yaml")["site"]
    locales = config["locales"]
    for locale, copy in locales.items():
        alternates = "\n".join(
            f'  <link rel="alternate" hreflang="{other}" href="{config["canonical_base"]}/{other}/index.html">'
            for other in locales
        )
        links = " · ".join(f'<a href="../{other}/index.html">{locales[other]["language_name"]}</a>' for other in locales)
        page = f'''<!doctype html>
<html lang="{locale}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{escape(copy["title"])} | {escape(config["brand"])}</title>
  <meta name="description" content="{escape(copy["description"])}">
  <meta property="og:title" content="{escape(copy["title"])}">
  <meta property="og:description" content="{escape(copy["description"])}">
  <meta property="og:type" content="website">
  <link rel="canonical" href="{config["canonical_base"]}/{locale}/index.html">
{alternates}
</head>
<body>
  <main>
    <p>SYNTHETIC / ANONYMIZED DEMO</p>
    <h1>{escape(copy["heading"])}</h1>
    <p>{escape(copy["description"])}</p>
    <nav>{links}</nav>
    <form id="inquiry">
      <h2>{escape(copy["call_to_action"])}</h2>
      <label>Product <input name="product" value="synthetic craft study"></label>
      <label>Role alias <input name="contact_alias" value="Synthetic Visitor"></label>
      <label>Message <textarea name="message" required>Requesting a demo consultation.</textarea></label>
      <button>Submit</button>
    </form>
    <output id="result" aria-live="polite"></output>
  </main>
  <script>
    document.querySelector('#inquiry').addEventListener('submit', async (event) => {{
      event.preventDefault();
      const fields = Object.fromEntries(new FormData(event.target));
      fields.locale = {json.dumps(locale)};
      const response = await fetch('/api/growth/inquiries', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify(fields)}});
      document.querySelector('#result').textContent = JSON.stringify(await response.json());
    }});
  </script>
</body>
</html>
'''
        destination = ROOT / "growth/sites" / locale / "index.html"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(page, encoding="utf-8")
        print(destination.relative_to(ROOT))


if __name__ == "__main__":
    generate()
