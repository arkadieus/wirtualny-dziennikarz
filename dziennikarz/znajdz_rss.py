# -*- coding: utf-8 -*-
"""Pomocnik konfiguracji: dla listy stron (gminy, parafie, osiedla, domy kultury) sprawdza, czy mają RSS.

Użycie:  python -I znajdz_rss.py https://gmina1.pl https://parafia2.pl ...
Wynik:   gotowe wpisy do sekcji "zwiad.rss" w konfiguracja.json (stdout). Strony bez RSS dodaj do "listy_html".
"""
import io, re, sys, json, urllib.request, concurrent.futures as cf

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0) wirtualny-dziennikarz/1.0"}
KANDYDACI = ("/feed/", "/rss", "/rss.xml", "/feed.xml", "/index.php?format=feed&type=rss")


def get(u, t=20):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read().decode("utf-8", "replace")


def znajdz(www):
    www = www.rstrip("/")
    try:                                     # najpierw link <link rel="alternate" type="application/rss+xml">
        h = get(www)
        m = re.search(r'<link[^>]+type=["\']application/(?:rss|atom)\+xml["\'][^>]*href=["\']([^"\']+)', h, re.I)
        if m:
            return www, m.group(1) if m.group(1).startswith("http") else www + "/" + m.group(1).lstrip("/")
    except Exception:
        pass
    for k in KANDYDACI:
        try:
            x = get(www + k)
            if "<rss" in x[:800] or "<feed" in x[:800]:
                return www, www + k
        except Exception:
            pass
    return www, None


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    with cf.ThreadPoolExecutor(8) as ex:
        wyn = list(ex.map(znajdz, sys.argv[1:]))
    print(json.dumps([{"nazwa": w, "typ": "gmina", "rss": r} for w, r in wyn if r], ensure_ascii=False, indent=1))
    bez = [w for w, r in wyn if not r]
    if bez:
        print("\nBez RSS (dodaj do listy_html z wzorem linku):", *bez, sep="\n  ")
