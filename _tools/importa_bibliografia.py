#!/usr/bin/env python3
"""Importa la bibliografia in formato Vancouver (HTML del vecchio WordPress)
e genera _data/publications.yml.

Uso: python3 -I _tools/importa_bibliografia.py bibliography.html > _data/publications.yml

Le voci che non rispettano il formato "Autori. Titolo. Rivista. Anno;..." sono
scritte con `raw:` e segnalate su stderr: vanno riviste a mano.
"""
import html
import re
import sys


def testo(path):
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"<[^>]+>", "", t)
    return html.unescape(t)


def voci(t):
    # Le voci sono "N." seguito da testo, fino al numero successivo.
    parti = re.split(r"(?m)^\s*(\d+)\.\s*$", t)
    for i in range(1, len(parti) - 1, 2):
        corpo = re.sub(r"\s+", " ", parti[i + 1]).strip()
        yield int(parti[i]), corpo


def analizza(corpo):
    m = re.match(r"^(?P<autori>.+?\.)\s+(?P<titolo>.+?[.?!])\s+(?P<rivista>[^.]+?\.)\s*(?P<anno>(?:19|20)\d{2})\b(?P<resto>[^.]*)", corpo)
    if not m:
        return None
    resto = m.group("resto").strip(" ;")
    return {
        "authors": m.group("autori").rstrip("."),
        "title": m.group("titolo"),
        "journal": m.group("rivista").rstrip("."),
        "year": int(m.group("anno")),
        "citation": resto,
    }


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


SEZIONI = ["Original Articles", "Proceedings of Meetings", "Clinical Communications"]


def main():
    t = testo(sys.argv[1])
    pos = [(t.find(n), n) for n in SEZIONI]
    pos = sorted(p for p in pos if p[0] >= 0) + [(len(t), None)]
    out, problemi = [], []
    for (a, nome), (b, _) in zip(pos, pos[1:]):
        for n, corpo in voci(t[a + len(nome):b]):
            v = analizza(corpo)
            if v is None:
                problemi.append((nome, n))
                anno = re.search(r"\b((?:19|20)\d{2})\b", corpo)
                out.append(f"- section: {q(nome)}\n  raw: {q(corpo)}\n  year: {anno.group(1) if anno else 0}\n")
                continue
            out.append(
                f"- section: {q(nome)}\n"
                f"  authors: {q(v['authors'])}\n"
                f"  title: {q(v['title'])}\n"
                f"  journal: {q(v['journal'])}\n"
                f"  year: {v['year']}\n"
                f"  citation: {q(v['citation'])}\n"
                f"  doi: \"\"\n  pmid: \"\"\n"
            )
    print("# Bibliografia. Aggiungere doi/pmid per generare i link.\n# Importata da WordPress; le voci con `raw` vanno riviste.\n")
    print("\n".join(out))
    print(f"{len(out)} voci, {len(problemi)} da rivedere: {problemi}", file=sys.stderr)


main()
