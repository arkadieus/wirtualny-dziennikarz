# -*- coding: utf-8 -*-
"""Buduje szkic artykułu z pliku tresc.py: kontrola faktów → artykul.html (podgląd) + artykul.md (do wklejenia w CMS).

Użycie:  python -I buduj.py ścieżka/do/tresc.py
Kod wyjścia: 0 = zbudowano, 2 = STOP z kontroli (temat wrażliwy bez zgody).

Zapis do Twojego CMS-a nie jest tu wbudowany, bo każdy portal ma inny. Dopisz własną funkcję zapisz_w_cms()
(API, MCP, WordPress REST itd.) — dostaje gotowy słownik z tytułem, leadem, treścią HTML i metadanymi.
"""
import io, os, re, sys, json, shutil, importlib.util, html as H

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig, kontrola

e = H.escape
STYL = """body{font:17px/1.65 Georgia,serif;max-width:760px;margin:2rem auto;padding:0 1rem;color:#1d1d1f}
h1{font:700 2rem/1.2 system-ui,sans-serif}h2{font:700 1.35rem/1.3 system-ui,sans-serif;margin-top:2rem}
.lead{font-size:1.1rem;color:#444}blockquote{border-left:4px solid #888;margin:1rem 0;padding:.2rem 1rem;color:#333}
.box{background:#f4f4f6;border-radius:8px;padding:1rem;margin:1.5rem 0;font:14px/1.5 system-ui,sans-serif}
.box pre{white-space:pre-wrap}small{color:#666}"""


def html_tresci(T):
    out = []
    for k, v in T.BODY:
        if k == "h":
            out.append("<h2>%s</h2>" % e(v))
        elif k in ("p", "ul"):
            out.append(v)
        elif k == "quote":
            out.append("<blockquote>%s</blockquote>" % v)
        elif k == "link":
            out.append('<p><a href="%s">Czytaj też</a></p>' % e(v))
    return "\n".join(out)


def markdown(T):
    md = ["# " + T.TITLE, "", T.SUMMARY, ""]
    for k, v in T.BODY:
        if k == "h":
            md += ["## " + v, ""]
        elif k == "quote":
            md += ["> " + kontrola.tekst(v), ""]
        elif k == "ul":
            md += ["- " + kontrola.tekst(li) for li in re.findall(r"<li[^>]*>(.*?)</li>", v, re.S)] + [""]
        elif k == "link":
            md += ["Czytaj też: " + v, ""]
        else:
            t = re.sub(r"</?strong>", "**", v)
            md += [kontrola.tekst(re.sub(r"<a [^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>", r"[\2](\1)", t)), ""]
    md += ["---", "Źródła:"] + ["- %s — %s" % (n, u) for n, u in getattr(T, "ZRODLA", [])]
    return "\n".join(md)


def zapisz_w_cms(dane):
    """Miejsce na integrację z Twoim portalem. Zwróć ID/URL szkicu albo None. Status zawsze: szkic, nigdy publikacja."""
    return None


def main(p):
    K = konfig.wczytaj()
    kod = kontrola.main(p)
    if kod == 2:
        print("STOP — szkic nie został zbudowany.")
        return 2
    spec = importlib.util.spec_from_file_location("tresc", p)
    T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
    kat = os.path.dirname(os.path.abspath(p))
    tresc = html_tresci(T)
    tytuly = "".join("<li>%s</li>" % e(t) for t in getattr(T, "TYTULY", [T.TITLE]))
    prompty = "".join("<h3>%s</h3><pre>%s</pre>" % (e(n), e(v)) for n, v in getattr(T, "PROMPTY", []))
    zrodla = "".join('<li><a href="%s">%s</a></li>' % (e(u), e(n)) for n, u in getattr(T, "ZRODLA", []))
    fakty = "".join("<li>%s — <small>%s</small></li>" % (e(a), e(b)) for a, b in getattr(T, "FAKTY", []))
    strona = """<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>
<p><small>%s · szkic · autor: %s</small></p><h1>%s</h1><p class="lead">%s</p>
%s
<div class="box"><b>Propozycje tytułów</b><ol>%s</ol></div>
<div class="box"><b>Źródła</b><ul>%s</ul><b>Fakty → źródło</b><ul>%s</ul></div>
<div class="box"><b>Zdjęcie</b><p>%s</p><p><small>%s</small></p>%s</div>
</body></html>""" % (e(T.TITLE), STYL, e(K["portal"]["nazwa"]), e(K.get("autor", {}).get("imie_nazwisko", "")),
                     e(T.TITLE), e(T.SUMMARY), tresc, tytuly, zrodla, fakty,
                     e(getattr(T, "IMG_ALT", "")), e(getattr(T, "IMG_CAPTION", "")), prompty)
    io.open(os.path.join(kat, "artykul.html"), "w", encoding="utf-8").write(strona)
    io.open(os.path.join(kat, "artykul.md"), "w", encoding="utf-8").write(markdown(T))

    wynik = zapisz_w_cms({"title": T.TITLE, "slug": getattr(T, "SLUG", ""), "summary": T.SUMMARY, "html": tresc,
                          "img_alt": getattr(T, "IMG_ALT", ""), "img_caption": getattr(T, "IMG_CAPTION", ""),
                          "meta": getattr(T, "CMS_META", {})})
    # kopia treści do serii — kontrola porównuje z nią kolejne artykuły
    shutil.copy(p, os.path.join(K["katalogi"]["artykuly"], os.path.basename(kat) + "_tresc.py"))
    slowa = len(kontrola.tekst(tresc).split())
    print("Zbudowano: %s | słów: %d | CMS: %s" % (os.path.join(kat, "artykul.html"), slowa, wynik or "brak integracji — wklej artykul.md ręcznie"))
    return 0


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.exit(main(sys.argv[1]))
