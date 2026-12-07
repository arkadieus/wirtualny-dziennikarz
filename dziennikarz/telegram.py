# -*- coding: utf-8 -*-
"""Raport dziennikarza na Telegram — tylko do jednego czatu właściciela.

Użycie:  python -I telegram.py "treść"      albo      python -I telegram.py --plik raport.txt
Token i czat: zmienne środowiskowe TELEGRAM_BOT_TOKEN i TELEGRAM_CHAT_ID,
a gdy ich brak — plik .env wskazany w konfiguracji (telegram.plik_env). Ten plik nie zawiera sekretów.
"""
import io, os, re, sys, json, urllib.request, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig


def _cfg():
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if tok and chat:
        return tok, chat
    K = konfig.wczytaj()
    env = K.get("telegram", {}).get("plik_env", ".env")
    env = env if os.path.isabs(env) else os.path.join(K["_baza"], env)
    if not os.path.exists(env):
        raise SystemExit("Brak TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID w środowisku i brak pliku %s" % env)
    t = io.open(env, encoding="utf-8").read()
    tok = tok or re.search(r"^TELEGRAM_BOT_TOKEN=(.+)$", t, re.M).group(1).strip()
    chat = chat or re.search(r"^TELEGRAM_CHAT_ID=(-?\d+)", t, re.M).group(1)
    return tok, chat


def wyslij(tekst):
    tok, chat = _cfg()
    ok = []
    for i in range(0, len(tekst), 3900):                      # limit Telegrama 4096 znaków
        data = urllib.parse.urlencode({"chat_id": chat, "text": tekst[i:i + 3900], "disable_web_page_preview": "true"}).encode()
        r = urllib.request.urlopen("https://api.telegram.org/bot%s/sendMessage" % tok, data=data, timeout=30)
        ok.append(json.loads(r.read()).get("ok"))
    return all(ok)


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    t = io.open(sys.argv[2], encoding="utf-8").read() if sys.argv[1] == "--plik" else " ".join(sys.argv[1:])
    print("wysłano" if wyslij(t) else "BŁĄD wysyłki")
