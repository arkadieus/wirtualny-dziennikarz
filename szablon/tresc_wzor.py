# -*- coding: utf-8 -*-
"""WZÓR pliku treści. Skopiuj do katalogu roboczego jako tresc.py i podmień wszystko.

Wymagane: TITLE, SUMMARY, BODY, ZRODLA, FAKTY.
Zalecane: SLUG, TYTULY, IMG_ALT, IMG_CAPTION, PROMPT_A, PROMPTY, CMS_META.
BODY: lista (typ, wartość); typy: "h" śródtytuł, "p" akapit HTML, "ul" lista HTML, "quote" cytat HTML, "link" adres powiązanego artykułu.
Liczby i daty poniżej są fikcyjne — to tylko pokaz formatu.
"""

TITLE = "Miasto podnosi opłatę za wodę o 12 procent. Uchwała pokazuje, za co naprawdę płacimy"
SLUG = "miasto-podnosi-oplate-za-wode-o-12-procent"
TYTULY = [TITLE,
          "Woda droższa o 12 procent. Czy podwyżka idzie na rury, czy na dług spółki?",
          "12 procent więcej za wodę od stycznia. Policzyliśmy, ile to dla czteroosobowej rodziny"]

SUMMARY = ("Od stycznia metr sześcienny wody i ścieków ma kosztować 14,20 zł zamiast 12,68 zł. "
           "Wniosek taryfowy pokazuje, że większość podwyżki to koszt energii, a nie inwestycje w sieć.")

IMG_ALT = "Kran w kuchni, z którego płynie strumień wody, w tle rozmyty licznik wody na ścianie"
IMG_CAPTION = "Podwyżka zaczyna się od kranu, ale jej przyczyna leży w rachunku za prąd. | Ilustracja wygenerowana przez AI"

BODY = [
 ("h", "Ile zapłacimy"),
 ("p", "<p>Według wniosku taryfowego cena metra sześciennego wody i ścieków wzrośnie z <strong>12,68 zł</strong> do <strong>14,20 zł</strong>.</p>"),
 ("p", "<p>Rodzina zużywająca 10 m³ miesięcznie zapłaci o 15,20 zł więcej.</p>"),
 ("h", "Skąd podwyżka"),
 ("p", "<p>Wniosek wskazuje koszt energii jako główny składnik wzrostu. Lekcja: taryfa mówi więcej niż komunikat prasowy.</p>"),
 ("h", "Pytania do urzędu"),
 ("ul", "<ul><li>Jaka część podwyżki trafi na wymianę sieci?</li><li>Czy spółka rozważała własne źródło energii?</li></ul>"),
]

ZRODLA = [
 ("Wniosek taryfowy, BIP gminy", "https://bip.example.pl/taryfa-2027.pdf"),
]

FAKTY = [
 ("12,68 zł → 14,20 zł za m³", "wniosek taryfowy, tabela 1 (BIP)"),
 ("10 m³ → 15,20 zł więcej", "wyliczenie: 10 × (14,20 − 12,68)"),
 ("12 procent", "wyliczenie: 14,20 / 12,68 = 1,12"),
]

PROMPT_A = """Photorealistic editorial photograph, 16:9. Close-up of a kitchen tap with running water, a water meter blurred in the background. Natural light, muted palette. No text, no logos."""
PROMPTY = [("Wersja A", PROMPT_A)]

CMS_META = {}          # dowolne pola, których potrzebuje Twoja integracja z CMS (kategoria, tagi, autor…)
# WRAZLIWE_ZGODA = True  # tylko po zgodzie właściciela na temat wrażliwy
