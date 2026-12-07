# -*- coding: utf-8 -*-
"""Pobiera kilka stron naraz i wyciąga czytelny tekst oraz linki do PDF — do teczki dokumentów.

Użycie:  python -I czytaj.py URL [URL ...]
Wynik:   <zrodla>/czytaj.txt
"""
import io, os, re, sys, html as H, urllib.request, concurrent.futures as cf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0) wirtualny-dziennikarz/1.0"}


def tekst(h):
    h = re.sub(r"(?is)<(script|style|nav|header|footer|aside|form|svg|noscript)[^>]*>.*?</\1>", " ", h)
    m = re.search(r"(?is)<(article|main)[^>]*>(.*)</\1>", h)
    if m:
        h = m.group(2)
    h = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</h\d>|</tr>", "\n", h)
    t = H.unescape(re.sub(r"<[^>]+>", " ", h))
    t = re.sub(r"[ \t\xa0]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t).strip()


def pobierz(url):
    try:
        h = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=170).read().decode("utf-8", "replace")
        pdf = sorted(set(re.findall(r'href=["\']([^"\']+\.pdf)["\']', h, re.I)))[:10]
        return url, tekst(h), pdf, None
    except Exception as e:
        return url, "", [], str(e)[:100]


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    cel = os.path.join(konfig.wczytaj()["katalogi"]["zrodla"], "czytaj.txt")
    with io.open(cel, "w", encoding="utf-8") as o, cf.ThreadPoolExecutor(5) as ex:
        for url, t, pdf, err in ex.map(pobierz, sys.argv[1:]):
            o.write("\n\n######## %s\n" % url)
            if err:
                o.write("BŁĄD: %s\n" % err); continue
            o.write(t[:6000] + "\n")
            if pdf:
                o.write("PDF: %s\n" % pdf)
    print("zapisano", cel)
