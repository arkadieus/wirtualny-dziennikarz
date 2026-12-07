# -*- coding: utf-8 -*-
"""Kontrola faktów przed zapisem szkicu. Czyta tresc.py artykułu i sprawdza typowe poślizgnięcia.

Użycie:  python -I kontrola.py ścieżka/do/tresc.py
Kod wyjścia: 0 = OK, 1 = ostrzeżenia (szkic wolno zapisać, uwagi idą do raportu),
             2 = STOP (temat wrażliwy — nie zapisywać bez decyzji człowieka).

Wymagane w tresc.py:
  FAKTY = [("teza lub liczba z tekstu", "skąd — dokument/URL"), ...]   — każda liczba z tekstu ma mieć źródło
  ZRODLA = [("nazwa", "url"), ...]
Opcjonalnie:
  WRAZLIWE_ZGODA = True   — właściciel zgodził się na temat wrażliwy
"""
import sys, io, re, os, glob, importlib.util

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig

DANE_OSOBOWE = [(r"\b\d{11}\b", "11 cyfr — PESEL?"), (r"\b\d{3}[ -]?\d{3}[ -]?\d{3}\b", "9 cyfr — numer telefonu?"),
                (r"[\w.+-]+@[\w-]+\.[\w.]+", "adres e-mail")]


def tekst(v):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", v)).strip()


def liczby(s):
    out = set()
    for m in re.finditer(r"\d[\d  ]*(?:[,.]\d+)?", s):
        n = re.sub(r"[  ]", "", m.group(0)).rstrip(",.")
        if len(n.replace(",", "").replace(".", "")) >= 2:
            out.add(n)
    return out


def modul(p, nazwa):
    spec = importlib.util.spec_from_file_location(nazwa, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def lekcje(body):
    return {m.group(1).strip().lower() for k, v in body if k in ("p", "ul")
            for m in re.finditer(r"Lekcja:\s*([^.]+\.)", tekst(v))}


def main(p):
    K = konfig.wczytaj()
    C = K.get("kontrola", {})
    miejsca = K.get("region", {}).get("miejsca_na_zdjecia", [])
    T = modul(p, "tresc_k")
    body = " ".join(tekst(v) for k, v in T.BODY if k != "link")
    caly = T.TITLE + " " + T.SUMMARY + " " + body
    stop, ostrz = [], []

    # 1. temat wrażliwy bez zgody
    if C.get("wrazliwe"):
        traf = sorted(set(m.group(0).lower() for m in re.finditer(C["wrazliwe"], caly, re.I)))
        if traf and not getattr(T, "WRAZLIWE_ZGODA", False):
            stop.append("Temat wrażliwy (%s) — potrzebna decyzja właściciela; po zgodzie ustaw WRAZLIWE_ZGODA = True." % ", ".join(traf[:6]))

    # 2. oskarżenie w tytule bez pytajnika
    if C.get("oskarzajace"):
        m = re.search(C["oskarzajace"], T.TITLE, re.I)
        if m and "?" not in T.TITLE:
            ostrz.append("Tytuł oskarża wprost (%s) — dokument musi to potwierdzić albo dodaj pytajnik." % m.group(0))

    # 3. dane osobowe
    for wz, opis in DANE_OSOBOWE:
        for m in re.finditer(wz, body):
            ostrz.append("Możliwe dane osobowe w treści: %s (%s)" % (m.group(0), opis))

    # 4. liczby bez źródła
    fakty = getattr(T, "FAKTY", None)
    if not fakty:
        ostrz.append("Brak listy FAKTY — każda liczba i nazwisko powinny mieć przypięte źródło.")
    else:
        pula = " | ".join(a + " | " + b for a, b in fakty) + " | " + " | ".join(n for n, u in getattr(T, "ZRODLA", []))
        znane = liczby(pula)
        dozw = set(C.get("numery_dozwolone", []))
        bez = sorted(n for n in liczby(body) if n not in znane and not re.fullmatch(r"(19|20)\d\d", n) and n not in dozw)
        if bez:
            ostrz.append("Liczby bez wpisu w FAKTY: " + ", ".join(bez[:15]))

    # 5. powtórzenia względem wcześniejszych artykułów serii
    stale = set(C.get("sekcje_stale", []))
    moje_h = {v.strip() for k, v in T.BODY if k == "h"} - stale
    moje_l = lekcje(T.BODY)
    kadr = lambda m: getattr(m, "PROMPT_A", "") + getattr(m, "IMG_ALT", "")
    moje_m = {n for n, wz in miejsca if re.search(wz, kadr(T), re.I)}
    for inny in glob.glob(os.path.join(K["katalogi"]["artykuly"], "*tresc*.py")):
        if os.path.abspath(inny) == os.path.abspath(p):
            continue
        try:
            T2 = modul(inny, "inny")
        except Exception:
            continue
        if getattr(T2, "TITLE", None) == T.TITLE or getattr(T2, "SLUG", 1) == getattr(T, "SLUG", 2):
            continue                                  # ten sam artykuł (kopia)
        b2 = getattr(T2, "BODY", []) or []
        nazwa = os.path.basename(inny)
        wsp_h = moje_h & {v.strip() for k, v in b2 if k == "h"}
        wsp_l = moje_l & lekcje(b2)
        wsp_m = moje_m & {n for n, wz in miejsca if re.search(wz, kadr(T2), re.I)}
        if wsp_h:
            ostrz.append("Śródtytuł powtórzony z %s: %s" % (nazwa, "; ".join(sorted(wsp_h))))
        if wsp_l:
            ostrz.append("Lekcja powtórzona z %s: %s" % (nazwa, "; ".join(sorted(wsp_l))))
        if wsp_m:
            ostrz.append("Zdjęcie: to samo miejsce co w %s (%s) — wybierz inny kadr." % (nazwa, ", ".join(sorted(wsp_m))))

    # 6. tylko media, bez dokumentu
    if C.get("urzedowe"):
        zr = " ".join(u for n, u in getattr(T, "ZRODLA", []))
        if not re.search(C["urzedowe"], zr, re.I):
            ostrz.append("Żadne źródło nie jest dokumentem urzędowym — relacja medialna to sygnał, nie źródło.")

    print("KONTROLA FAKTÓW —", os.path.basename(os.path.dirname(os.path.abspath(p))) or p)
    for s in stop: print("  STOP:", s)
    for o in ostrz: print("  uwaga:", o)
    if not stop and not ostrz: print("  OK — brak uwag")
    return 2 if stop else (1 if ostrz else 0)


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.exit(main(sys.argv[1]))
