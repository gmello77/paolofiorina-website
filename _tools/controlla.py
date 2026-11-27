#!/usr/bin/env python3
"""Controlli prima della pubblicazione.

Costruisce il sito di produzione in una cartella temporanea e verifica:
  1. link, immagini, CSS e script locali puntano a file esistenti;
  2. i blocchi JSON-LD sono JSON valido;
  3. in _site non finiscono file riservati (WordPress, dump SQL, config, ecc.);
  4. ogni pagina ha <title> e meta description.

Uso: python3 _tools/controlla.py   (exit code 1 se ci sono errori)
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://www.paolofiorina.com"
RISERVATI = ["wp-config.php", "wp-admin", "wp-content", "wp-includes", "legacy",
             "CLAUDE.md", "Gemfile", "Gemfile.lock", "_tools", ".env"]
RISERVATI_EXT = (".sql", ".php", ".bak", ".zip")


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.jsonld, self.title, self.desc = [], [], False, False
        self._in_ld = self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for k in ("href", "src"):
            if a.get(k) and tag in ("a", "link", "img", "script", "iframe", "source"):
                self.refs.append((tag, a[k]))
        if tag == "meta" and a.get("name") == "description" and a.get("content"):
            self.desc = True
        if tag == "script" and a.get("type") == "application/ld+json":
            self._in_ld = True
            self.jsonld.append("")
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_ld = False
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_ld:
            self.jsonld[-1] += data
        if self._in_title and data.strip():
            self.title = True


def esiste(site, pagina, ref):
    u = urlparse(ref)
    if u.scheme in ("http", "https"):
        if not ref.startswith(SITE_URL):
            return True  # link esterno: non controllato
        path = u.path
    elif u.scheme in ("mailto", "tel", "data", "javascript") or ref.startswith("#"):
        return True
    else:
        path = u.path
    if not path:
        return True
    path = unquote(path)
    base = site if path.startswith("/") else (site / pagina).parent
    target = (base / path.lstrip("/")).resolve() if path.startswith("/") else (base / path).resolve()
    return target.is_file() or (target.is_dir() and (target / "index.html").is_file())


def main():
    errori = []
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, JEKYLL_ENV="production", TZ="Europe/Rome")
        r = subprocess.run(["bundle", "exec", "jekyll", "build", "--destination", tmp],
                           cwd=ROOT, env=env, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout, r.stderr)
            sys.exit("Build fallita")
        site = Path(tmp)

        for p in site.rglob("*"):
            rel = p.relative_to(site)
            if rel.parts[0] in RISERVATI or p.name in RISERVATI or p.suffix in RISERVATI_EXT:
                errori.append(f"file riservato in _site: {rel}")

        pagine = 0
        for html in site.rglob("*.html"):
            rel = html.relative_to(site)
            pagine += 1
            parser = Pagina()
            parser.feed(html.read_text(encoding="utf-8"))
            if not parser.title:
                errori.append(f"{rel}: manca <title>")
            if not parser.desc and rel.name != "404.html":
                errori.append(f"{rel}: manca la meta description")
            for blocco in parser.jsonld:
                try:
                    json.loads(blocco)
                except ValueError as e:
                    errori.append(f"{rel}: JSON-LD non valido ({e})")
            for tag, ref in parser.refs:
                if not esiste(site, rel, ref):
                    errori.append(f"{rel}: <{tag}> punta a un file inesistente: {ref}")

    if errori:
        print("\n".join(sorted(set(errori))))
        print(f"\n{len(set(errori))} errori")
        sys.exit(1)
    print(f"OK: {pagine} pagine controllate")


main()
