# -*- coding: utf-8 -*-
"""Zwiad: zbiera świeże wpisy z BIP-u, stron gmin, RSS-ów i lokalnych mediów.

Użycie:  python -I zwiad.py [godzin_wstecz] [--bez-bip]
Wynik:   <zrodla>/zwiad.json i <zrodla>/zwiad.txt (katalog z konfiguracji)
Zbiera tylko tytuły, daty i linki. Treści innych redakcji są sygnałem, nie materiałem do kopiowania.
"""
import io, os, re, sys, json, time, html as H, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
K = konfig.wczytaj()
Z = K.get("zwiad", {})
GODZIN = next((int(a) for a in sys.argv[1:] if a.isdigit()), Z.get("domyslne_okno_godzin", 48))
BEZ_BIP = "--bez-bip" in sys.argv
TERAZ = datetime.now(timezone.utc)
OD = TERAZ - timedelta(hours=GODZIN)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0) wirtualny-dziennikarz/1.0"}
TZ = timezone(timedelta(hours=K.get("region", {}).get("strefa_czasowa_godzin", 1)))
SZUM = re.compile(Z["szum"], re.I) if Z.get("szum") else None
WAGI = [(w, p, t) for w, p, t in Z.get("wagi", [])]

wpisy, bledy = [], []


def pobierz(url, t=30, proby=3):
    for i in range(proby):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t).read()
        except Exception:
            if i == proby - 1:
                raise
            time.sleep(3 * (i + 1))


def ocen(tytul):
    w, tagi = 0, []
    for wz, pkt, tag in WAGI:
        if re.search(wz, tytul, re.I):
            w += pkt
            tagi.append(tag)
    return w, tagi


def dodaj(zrodlo, typ, tytul, link, kiedy):
    tytul = re.sub(r"\s+", " ", H.unescape(tytul or "")).strip()
    if not tytul or (SZUM and SZUM.search(tytul)):
        return
    w, tagi = ocen(tytul)
    if typ == "media":
        w = max(w, 1)              # media liczą się jako sygnał, nie źródło
    elif typ == "parafia" and w == 0:
        return                     # rutyna bez sygnału
    wpisy.append({"zrodlo": zrodlo, "typ": typ, "tytul": tytul, "link": link,
                  "kiedy": kiedy.isoformat() if kiedy else None, "waga": w, "tagi": tagi})


def rejestr_bip(cfg):
    """Tabela 'rejestr zmian' BIP-u, czytana strona po stronie aż do początku okna."""
    widziane, strona, stop = set(), 1, False
    kt, kd, fmt = cfg.get("kolumna_tytulu", 1), cfg.get("kolumna_daty", 2), cfg.get("format_daty", "%Y-%m-%d %H:%M")
    while not stop and strona <= cfg.get("maks_stron", 40):
        url = cfg["pierwsza_strona"] if strona == 1 else cfg["kolejne_strony"] % strona
        try:
            h = pobierz(url, 90).decode("utf-8", "replace")
        except Exception as e:
            bledy.append("%s str. %d: %s" % (cfg["nazwa"], strona, e)); break
        for r in re.findall(r"<tr[^>]*>(.*?)</tr>", h, re.I | re.S):
            c = [H.unescape(re.sub(r"<[^>]+>|\s+", " ", x)).strip()
                 for x in re.findall(r"<td[^>]*>(.*?)</td>", r, re.I | re.S)]
            m = re.search(r'href=["\']([^"\']+)', r)
            if len(c) <= max(kt, kd) or not m:
                continue
            try:
                kiedy = datetime.strptime(c[kd], fmt).replace(tzinfo=TZ)
            except ValueError:
                continue
            if kiedy < OD:
                stop = True; break
            link = urllib.parse.urljoin(url, m.group(1))
            if link not in widziane:
                widziane.add(link)
                dodaj(cfg["nazwa"], "bip", c[kt], link, kiedy)
        strona += 1
        time.sleep(0.6)
    return strona - 1


def rss(nazwa, typ, url):
    try:
        root = ET.fromstring(pobierz(url).lstrip())
    except Exception as e:
        bledy.append("%s: %s" % (nazwa, str(e)[:80])); return
    for it in root.iter("item"):
        d = it.findtext("pubDate")
        try:
            kiedy = parsedate_to_datetime(d) if d else None
        except Exception:
            kiedy = None
        if kiedy and kiedy.tzinfo is None:
            kiedy = kiedy.replace(tzinfo=TZ)
        if kiedy and kiedy < OD:
            continue
        dodaj(nazwa, typ, it.findtext("title") or "", (it.findtext("link") or "").strip(), kiedy)


def lista_html(nazwa, typ, url, wzor, ile=10):
    """Strony bez RSS i bez dat: bierzemy pierwsze pozycje listy."""
    try:
        h = pobierz(url).decode("utf-8", "replace")
    except Exception as e:
        bledy.append("%s: %s" % (nazwa, str(e)[:80])); return
    n = 0
    for href, txt in re.findall(r'<a[^>]+href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', h, re.I | re.S):
        full = urllib.parse.urljoin(url, href)
        t = re.sub(r"<[^>]+>|\s+", " ", txt).strip()
        if re.search(wzor, full) and len(t) > 15:
            dodaj(nazwa, typ, t, full, None)
            n += 1
            if n >= ile:
                break


strony = 0
if Z.get("rejestr_bip") and not BEZ_BIP:
    strony = rejestr_bip(Z["rejestr_bip"])
for z in Z.get("rss", []):
    rss(z["nazwa"], z.get("typ", "gmina"), z["rss"])
for z in Z.get("listy_html", []):
    lista_html(z["nazwa"], z.get("typ", "gmina"), z["url"], z["wzor_linku"])

uniq = {}
for w in wpisy:
    uniq.setdefault(w["link"], w)
wpisy = sorted(uniq.values(), key=lambda x: x["kiedy"] or "", reverse=True)
wpisy = sorted(wpisy, key=lambda x: -x["waga"])          # stabilnie: waga, potem data

ZR = K["katalogi"]["zrodla"]
json.dump({"od": OD.isoformat(), "do": TERAZ.isoformat(), "stron_bip": strony, "wpisy": wpisy, "bledy": bledy},
          io.open(os.path.join(ZR, "zwiad.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

with io.open(os.path.join(ZR, "zwiad.txt"), "w", encoding="utf-8") as o:
    o.write("Okno: ostatnie %d h · strony rejestru BIP: %d · wpisów po odsianiu: %d\n" % (GODZIN, strony, len(wpisy)))
    o.write("Wg źródła: %s\n" % dict(Counter(w["zrodlo"] for w in wpisy)))
    if bledy:
        o.write("Błędy: %s\n" % bledy)
    o.write("\n=== NAJWYŻSZA WAGA ===\n")
    for w in [x for x in wpisy if x["typ"] != "media"][:45]:
        o.write("[%d] %-28s %s\n      %s | %s\n      %s\n" % (w["waga"], ",".join(w["tagi"])[:28], w["tytul"][:110],
                                                       w["zrodlo"][:60], (w["kiedy"] or "")[:16], w["link"]))
    o.write("\n=== MEDIA (sygnał, czym żyje region) ===\n")
    for w in [x for x in wpisy if x["typ"] == "media"][:40]:
        o.write("  %-17s %s\n" % (w["zrodlo"][:17], w["tytul"][:110]))

print("Zwiad: %d wpisów, błędów %d → %s" % (len(wpisy), len(bledy), os.path.join(ZR, "zwiad.txt")))
