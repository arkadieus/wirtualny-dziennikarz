# Wirtualny dziennikarz

Skill dla [Claude Code](https://claude.com/claude-code), który codziennie przygotowuje **jeden udokumentowany szkic artykułu** dla lokalnego portalu informacyjnego:

1. **zwiad** — zbiera świeże wpisy z BIP-u, stron gmin, RSS-ów i lokalnych mediów, waży je i odsiewa rutynę;
2. **selekcja** — sprawdza, czy portal już o tym pisał;
3. **teczka** — pobiera dokumenty źródłowe;
4. **pisanie** — artykuł w ustalonym stylu, z listą faktów przypiętych do źródeł;
5. **kontrola faktów** — liczby bez źródła, dane osobowe, oskarżające tytuły, tematy wrażliwe, powtórzenia względem wcześniejszych artykułów;
6. **szkic** — `artykul.html` (podgląd) i `artykul.md` (do wklejenia w CMS);
7. **raport** — krótka wiadomość na Telegram do właściciela.

Narzędzie **nie publikuje**. Publikuje zawsze człowiek.

## Wymagania

- Python 3.9+ (tylko biblioteka standardowa)
- Claude Code (skill steruje przebiegiem; skrypty działają też samodzielnie)
- opcjonalnie: bot Telegram do raportów

## Instalacja

```bash
git clone https://github.com/<konto>/wirtualny-dziennikarz.git
cd wirtualny-dziennikarz
cp konfiguracja.przyklad.json konfiguracja.json
```

Skill dla Claude Code: skopiuj albo podlinkuj katalog do `~/.claude/skills/wirtualny-dziennikarz/` (musi tam leżeć `SKILL.md`).

## Konfiguracja pod siebie

Wszystko, co zależy od regionu i portalu, jest w `konfiguracja.json`:

| Sekcja | Co ustawiasz |
|---|---|
| `region` | miasto, strefa czasowa, rozpoznawalne miejsca na zdjęcia (kontrola pilnuje, żeby się nie powtarzały) |
| `autor` | imię i nazwisko, opis stylu albo ścieżka do własnego przewodnika stylu |
| `portal` | nazwa, adres, wzór adresu wyszukiwarki (`{q}` = hasło) |
| `zwiad.rejestr_bip` | tabela „rejestr zmian” BIP-u (jeśli Twój BIP ją ma; inaczej usuń) |
| `zwiad.rss` / `zwiad.listy_html` | źródła z RSS i strony bez RSS (lista + wzór linku) |
| `zwiad.szum` / `zwiad.wagi` | co odrzucać i co podbija wagę tematu |
| `kontrola` | tematy wrażliwe, słowa oskarżające, domeny urzędowe |
| `katalogi` | gdzie trzymać zwiad, serię artykułów i katalogi robocze |

Pomocnik: `python -I dziennikarz/znajdz_rss.py https://gmina1.pl https://gmina2.pl` sprawdza, które strony mają RSS, i wypisuje gotowe wpisy do konfiguracji.

### Telegram

Ustaw zmienne środowiskowe `TELEGRAM_BOT_TOKEN` i `TELEGRAM_CHAT_ID` albo utwórz plik `.env` obok konfiguracji:

```
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
```

`.env` jest w `.gitignore` — nie commituj go.

### Twój CMS

Każdy portal ma inny panel, więc zapis szkicu w CMS-ie to jedna funkcja do dopisania: `zapisz_w_cms()` w `dziennikarz/buduj.py`. Dostaje tytuł, lead, treść HTML i metadane (`CMS_META` z `tresc.py`). Bez niej dostajesz `artykul.md` do wklejenia ręcznie. Integracja powinna zapisywać wyłącznie szkic, nigdy publikować.

## Ręczne uruchomienie

```bash
python -I dziennikarz/zwiad.py 30
python -I dziennikarz/portal.py "podwyżka wody" "taryfa"
python -I dziennikarz/czytaj.py https://bip.example.pl/dokument.html
mkdir -p dane/robocze/art1 && cp szablon/tresc_wzor.py dane/robocze/art1/tresc.py
python -I dziennikarz/buduj.py dane/robocze/art1/tresc.py
python -I dziennikarz/telegram.py --plik raport.txt
```

Codzienny przebieg najwygodniej ustawić jako zadanie cykliczne w Claude Code („dziennikarz” rano).

## Zasady, których narzędzie pilnuje

- każda liczba w tekście ma źródło na liście `FAKTY`;
- relacja medialna to sygnał, nie źródło — artykuł potrzebuje dokumentu urzędowego;
- tematy wrażliwe (dzieci, zmarli, przemoc, uzależnienia…) wymagają zgody człowieka;
- oskarżenie w tytule tylko z pytajnikiem albo z dokumentem, który je potwierdza;
- bez kopiowania treści innych redakcji.

## Licencja

MIT — zobacz [LICENSE](LICENSE).
