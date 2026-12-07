# -*- coding: utf-8 -*-
"""Wczytuje konfigurację dziennikarza.

Kolejność: zmienna środowiskowa DZIENNIKARZ_KONFIG → konfiguracja.json w katalogu projektu.
Ścieżki z sekcji "katalogi" są liczone względem katalogu, w którym leży plik konfiguracji.
"""
import io, os, json

PROJEKT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sciezka_konfiguracji():
    return os.environ.get("DZIENNIKARZ_KONFIG") or os.path.join(PROJEKT, "konfiguracja.json")


def wczytaj():
    p = sciezka_konfiguracji()
    if not os.path.exists(p):
        raise SystemExit("Brak pliku konfiguracji: %s\nSkopiuj konfiguracja.przyklad.json jako konfiguracja.json i uzupełnij." % p)
    k = json.load(io.open(p, encoding="utf-8"))
    baza = os.path.dirname(os.path.abspath(p))
    kat = k.setdefault("katalogi", {})
    for nazwa, dom in (("zrodla", "dane/zrodla"), ("artykuly", "dane/artykuly"), ("robocze", "dane/robocze")):
        v = kat.get(nazwa) or dom
        kat[nazwa] = v if os.path.isabs(v) else os.path.join(baza, v)
        os.makedirs(kat[nazwa], exist_ok=True)
    k["_baza"] = baza
    return k
