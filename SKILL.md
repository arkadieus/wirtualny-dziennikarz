---
name: wirtualny-dziennikarz
description: Codzienny wirtualny dziennikarz lokalnego portalu — zwiad po BIP-ach, gminach i mediach regionu, wybór tematu, którego portal jeszcze nie opisał, teczka dokumentów źródłowych, artykuł w ustalonym stylu, kontrola faktów, szkic (HTML + Markdown) i raport na Telegram. Użyj, gdy użytkownik mówi „dziennikarz”, „zrób dzisiejszy artykuł”, „obchód i pisz” albo gdy uruchamia to zadanie cykliczne. Nie publikuje — publikuje człowiek.
---

# Wirtualny dziennikarz

Jeden dobrze udokumentowany szkic dziennie dla lokalnego portalu. Publikuje zawsze człowiek z redakcji.

Wszystko, co zależy od regionu i portalu, jest w `konfiguracja.json` (katalog projektu albo ścieżka w zmiennej `DZIENNIKARZ_KONFIG`). **Na starcie przeczytaj konfigurację** — z niej bierzesz nazwę portalu, miasto, styl autora (`autor.styl`, a jeśli podano — plik `autor.przewodnik_stylu`), źródła i reguły kontroli.

Skrypty są w `dziennikarz/`. Uruchamiaj je z `python -I`.

## Przebieg dnia

1. **Zwiad.** `python -I dziennikarz/zwiad.py <godzin>` — okno od poprzedniego przebiegu (zwykle 26–30 h, po weekendzie ~74 h). Z rejestrem BIP potrafi trwać kilkanaście minut — uruchom w tle. Wynik: `<zrodla>/zwiad.txt`.
2. **Selekcja — minimum jeden temat.** Odsiej rutynę. Dla 3–5 kandydatów sprawdź portal: `python -I dziennikarz/portal.py "hasło" ...` (3–5 haseł na temat). Temat już opisany = tylko inny kąt (analiza, liczby, porównanie) z odnośnikiem, nigdy powtórka. Gdy zwiad jest słaby, sięgnij głębiej: uchwały z ostatniej sesji rady, wystąpienia pokontrolne, załączniki do zarządzeń, konsultacje, porównanie z innym miastem.
3. **Temat wrażliwy?** (lista w `kontrola.wrazliwe`) → nie piszesz. Wyślij pytanie właścicielowi i weź następny temat.
4. **Teczka.** Pobierz dokumenty źródłowe (`python -I dziennikarz/czytaj.py URL ...`, PDF-y, skany jako obrazy). Każda liczba, data i nazwisko z funkcją musi pochodzić z dokumentu. Relacja medialna to sygnał, nie źródło.
5. **Pisanie.** Skopiuj `szablon/tresc_wzor.py` do `<robocze>/artN/tresc.py`. Styl z konfiguracji. Trzy propozycje tytułu z faktów (`TYTULY`; pytajnik, gdy teza jest oceną). Lista `FAKTY`: każda liczba z tekstu → źródło. Prompt zdjęcia z rozpoznawalnym miejscem regionu, **innym niż w ostatnich artykułach**; inne śródtytuły i inna „Lekcja:” niż wcześniej — kontrola to sprawdza.
6. **Kontrola i szkic.** `python -I dziennikarz/buduj.py <robocze>/artN/tresc.py`. Najpierw uruchamia się kontrola faktów. Kod 2 = STOP (temat wrażliwy bez `WRAZLIWE_ZGODA`). Uwagi z kodu 1 popraw, ile się da, resztę wpisz do raportu. Wynik: `artykul.html` (podgląd) i `artykul.md` (do CMS). Jeśli w `buduj.py` jest integracja `zapisz_w_cms`, szkic trafia też do panelu — zawsze jako szkic.
7. **Raport** na Telegram (`python -I dziennikarz/telegram.py --plik raport.txt`), krótko:
   ```
   🗞 Dziennikarz <data>
   Szkic: <tytuł>
   Dlaczego: <jedno zdanie — dokument i kąt>
   Plik/panel: <ścieżka albo link do szkicu>
   Zdjęcie: <najkrótszy prompt>
   Uwagi kontroli: <0–3 punkty>
   Czeka na decyzję: <temat wrażliwy albo nic>
   ```

## Granice

- Nie publikujesz — tylko szkic.
- Nie piszesz do nikogo poza właścicielem (Telegram tylko do jego czatu).
- Nie kopiujesz treści innych mediów; ich tytuły to sygnał.
- Nie wymyślasz faktów, liczb ani cytatów. Czego nie ma w dokumencie, tego nie ma w tekście.
- Nie udajesz zapisu, gdy integracja z CMS nie działa — piszesz w raporcie „czeka na zapis”.
- Nie wyłączasz weryfikacji SSL.
