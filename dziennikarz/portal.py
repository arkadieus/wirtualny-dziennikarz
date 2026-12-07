# -*- coding: utf-8 -*-
"""Czy portal już o tym pisał? Odpytuje publiczną wyszukiwarkę portalu z konfiguracji.

Użycie:  python -I portal.py "hasło 1" "hasło 2" ...      (wynik: JSON na stdout)
Z kodu:  from portal import sprawdz; sprawdz(["parkowanie", "budżet obywatelski"])

Jeśli Twój portal ma API, podmień funkcję _szukaj na wywołanie API — reszta przebiegu się nie zmienia.
"""
import io, os, re, sys, json, html, urllib.request, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0) wirtualny-dziennikarz/1.0"}


def _szukaj(hasla, p):
    wyn = {}
    wzor = p.get("wzor_linku_artykulu", "/[^\"#?]+")
    for h in hasla:
        u = p["wyszukiwarka"].replace("{q}", urllib.parse.quote(h))
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode("utf-8", "ignore")
        seen, lista = set(), []
        for href, t in re.findall(r'<a[^>]+href="(%s)"[^>]*>(.*?)</a>' % wzor, r, re.S):
            t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()
            if len(t) > 15 and href not in seen:
                seen.add(href)
                lista.append({"tytul": t, "url": urllib.parse.urljoin(p["adres"], href)})
        wyn[h] = lista[:10]
    return wyn


def sprawdz(hasla):
    p = konfig.wczytaj()["portal"]
    return {"portal": p["nazwa"], "wyniki": _szukaj(hasla, p)}


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    print(json.dumps(sprawdz(sys.argv[1:]), ensure_ascii=False, indent=1))
