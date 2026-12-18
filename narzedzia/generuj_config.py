#!/usr/bin/env python3
"""Generuje public/admin/config.yml dla Sveltia CMS z jednego opisu pól.

Uruchom z katalogu głównego repozytorium:  python3 narzedzia/generuj_config.py
Plik wynikowy nie używa kotwic YAML (Sveltia czyta YAML ściśle), więc pola powtarzają się jawnie.
Zmieniasz model treści tutaj, a nie w config.yml.

Układ panelu (claude/CMS_panele_redakcji_v1.md, decyzje z 19.11.2026):
  lewa kolumna: Strony (kolejność menu) · Strony kampanii · Pytania i odpowiedzi · Elementy wspólne
  na stronie: Nazwa strony · Wejście · Rozdziały · Wyszukiwarki (SEO) · Streszczenie dla AI (GEO)
  układ rozdziałów i bloków zablokowany na stronach z menu (D2), wolny na stronach kampanii
  zapis = wersja robocza z podglądem na Netlify, „Opublikuj” wysyła na witrynę (D1, publish_mode: preview)
Listy adresów (Link wewnętrzny, link pod odpowiedzią) skrypt buduje z plików treści, więc po dodaniu
rozdziału albo zmianie jego nazwy trzeba go uruchomić ponownie.
"""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "admin" / "config.yml"
C = ROOT / "src" / "content"

# ---------------------------------------------------------------- klocki pól

def s(name, label, hint=None, required=False, **kw):
    f = {"label": label, "name": name, "widget": "string", "required": required}
    if hint: f["hint"] = hint
    f.update(kw)
    return f

def t(name, label, hint=None, required=False, **kw):
    f = {"label": label, "name": name, "widget": "text", "required": required}
    if hint: f["hint"] = hint
    f.update(kw)
    return f

def md(name, label, hint=None, required=False):
    f = {"label": label, "name": name, "widget": "markdown", "required": required,
         "modes": ["rich_text", "raw"],
         "buttons": ["bold", "italic", "link", "bulleted-list", "numbered-list"],
         "editor_components": []}
    if hint: f["hint"] = hint
    return f

def b(name, label, default=False, hint=None, **kw):
    f = {"label": label, "name": name, "widget": "boolean", "default": default, "required": False}
    if hint: f["hint"] = hint
    f.update(kw)
    return f

def obj(name, label, fields, collapsed=True, hint=None, summary=None, required=False):
    f = {"label": label, "name": name, "widget": "object", "collapsed": collapsed,
         "required": required, "fields": fields}
    if hint: f["hint"] = hint
    if summary: f["summary"] = summary
    return f

def lst(name, label, fields=None, field=None, summary=None, hint=None, collapsed=True, **kw):
    f = {"label": label, "name": name, "widget": "list", "required": False, "collapsed": collapsed}
    if fields is not None: f["fields"] = fields
    if field is not None: f["field"] = field
    if summary: f["summary"] = summary
    if hint: f["hint"] = hint
    f.update(kw)
    return f

def sel(name, label, options, default=None, hint=None, multiple=False, required=False, **kw):
    f = {"label": label, "name": name, "widget": "select", "options": options,
         "multiple": multiple, "required": required}
    if default is not None: f["default"] = default
    if hint: f["hint"] = hint
    f.update(kw)
    return f

def img(name, label, folder, hint=None):
    f = {"label": label, "name": name, "widget": "image", "required": False,
         "media_folder": f"/public/images/{folder}", "public_folder": f"/images/{folder}"}
    if hint: f["hint"] = hint
    return f

# Od 3.12.2026 układ jest swobodny na każdej stronie: rozdziały i moduły można dodać, usunąć i przestawić.
# Pusty moduł albo pusty rozdział nie pokazuje się na stronie i nie zatrzymuje publikacji.

ZAKAZANE = ("Słowa zakazane: senior, aktywny senior, podopieczny, osoba w wieku senioralnym, złota jesień, "
            "jesień życia, srebrna gospodarka, aktywizacja, monitoring, kontrola, nadzór, opiekun, kompleksowy, "
            "dedykowany, innowacyjny, nowoczesny, rewolucyjny.")

TONY = [
    {"label": "t1 · rozdział (na przemian z t2)", "value": "t1"},
    {"label": "t2 · rozdział (na przemian z t1)", "value": "t2"},
    {"label": "t3", "value": "t3"},
    {"label": "t4 · spokój, sprawy praktyczne", "value": "t4"},
    {"label": "t5 · cena", "value": "t5"},
]

# ---------------------------------------------------------------- listy wyboru z plików treści

def wczytaj(p):
    return yaml.safe_load(p.read_text(encoding="utf-8"))

UST = wczytaj(C / "ustawienia" / "witryna.yml")
STRONY_TRESC = {p.stem: wczytaj(p) for p in sorted((C / "strony").glob("*.yml"))}
PO_ADRESIE = {d["seo"]["adres"]: d for d in STRONY_TRESC.values()}
# Nazwa strony stoi tylko w pliku strony (strona.nazwa); lista stron w Ustawieniach daje kolejność menu i stopki.
for _l in UST["nawigacja"]["strony"]:
    _l["tekst"] = PO_ADRESIE[_l["adres"]]["strona"]["nazwa"] if _l["adres"] in PO_ADRESIE else _l.get("tekst") or _l["adres"]

def skrot(tx, n=48):
    tx = " ".join((tx or "").split())
    return tx if len(tx) <= n else tx[:n - 1].rstrip() + "…"

def adresy_do_wyboru():
    """Strony w kolejności menu, a pod każdą jej rozdziały z kotwicą; na końcu strony prawne."""
    opcje = []
    for l in UST["nawigacja"]["strony"]:
        d = PO_ADRESIE.get(l["adres"])
        opcje.append({"label": l["tekst"], "value": l["adres"]})
        if not d:
            continue
        baza_adresu = "/" if l["adres"] == "/" else l["adres"]
        czesci = ([d["wejscie"]] if d["wejscie"].get("kotwica") else []) + list(d.get("sekcje") or [])
        for r in czesci:
            if not r.get("kotwica"):
                continue
            nazwa = r.get("etykieta") or skrot(r.get("h2") or r.get("h1"))
            opcje.append({"label": f"{l['tekst']} › {nazwa}", "value": f"{baza_adresu}#{r['kotwica']}"})
    for l in UST["stopka"]["linki_prawne"]:
        opcje.append({"label": l["tekst"], "value": l["adres"]})
    return opcje

ADRESY = adresy_do_wyboru()

def adres_z_listy(name="adres", label="Dokąd prowadzi", hint=None):
    return sel(name, label, ADRESY, hint=hint or "Strona albo rozdział. Nowy rozdział pojawi się na liście po przebudowie konfiguracji panelu.")

# ---------------------------------------------------------------- wspólne pola stron

def kotwica(readonly=False):
    f = s("kotwica", "Kotwica (adres rozdziału po #)",
          hint=("Małe litery, bez polskich znaków, słowa łączone łącznikiem, np. tematy-sezonow. "
                "Bez kotwicy rozdział nie trafi do menu „Na stronie”. Zmiana kotwicy psuje linki do rozdziału."),
          pattern=["^[a-z0-9-]*$", "Tylko a–z, cyfry i łącznik"])
    if readonly:
        f["readonly"] = True
    return f

def etykieta():
    return s("etykieta", "Nazwa rozdziału w menu („Na stronie …”)",
             hint="Krótko, 1–4 słowa. Puste pole = rozdziału nie ma w menu.")

def ton():
    return sel("ton", "Ton tła rozdziału", TONY, default="t1",
               hint="Sąsiednie rozdziały nie mają tego samego tonu.")

def alt():
    return s("alt", "Tekst alternatywny (alt)", maxlength=125, hint=(
        "Co naprawdę widać, słowami strony (mama, córka, opowiada, rozmowa). Jedno zdanie, 50–125 znaków. "
        "Nigdy „Arthur”, „arthurozmowy” ani „AI” przy zdjęciu człowieka."))

def zdjecie(label, hint, telefon=False, komputer=False):
    pola = [img("plik", "Plik zdjęcia (4:3, na telefon)" if komputer else "Plik zdjęcia", "strony")]
    if telefon:
        pola.append(img("plik_telefon", "Kadr 4:3 na telefon", "strony",
                        hint="Na telefonie zamiast zdjęcia 21:9 stoi ten kadr (1200 × 900)."))
    if komputer:
        pola.append(img("plik_komputer", "Kadr 3:4 na komputer", "strony",
                        hint="Na komputerze (od 1000 px) zdjęcie stoi pod H2 w lewej kolumnie, w tym kadrze (900 × 1200). "
                             "Bez niego rozdział ma układ z tekstem 7/12 i zdjęciem 4:3 obok."))
    pola += [alt(), b("widoczne", "Pokaż zdjęcie", True)]
    return obj("zdjecie", label, fields=pola, hint=(
        hint + " Nazwa pliku: arthurozmowy-{strona}-{treść}-{format}.webp. "
        "Obróbka promptem „Xiaomi – Huawei Style” (Księga, rozdz. 17), bez odmładzania."))

def lid(label="Lid (kursywa pod nagłówkiem)"):
    return md("lid", label, hint="Jeden akapit, który streszcza rozdział. " + ZAKAZANE)

def faq_rel(min_=None, max_=None, label="Pytania z listy"):
    f = {"label": label, "name": "pytania", "widget": "relation", "required": False,
         "collection": "_singletons", "file": "pytania",
         "value_field": "pytania.*.id", "search_fields": ["pytania.*.pytanie"],
         "display_fields": ["pytania.*.pytanie"], "multiple": True}
    if min_: f["min"] = min_
    if max_: f["max"] = max_
    return f

# ---------------------------------------------------------------- bloki (jeden typ = jeden moduł makiety)

B_TEKST = obj("tekst", "Tekst akapitu", summary="Tekst akapitu: {{fields.tekst}}", fields=[
    md("tekst", "Tekst", hint=("Akapity oddzielaj pustą linią. Znaczniki: {firma} (dane firmy), {email}, {telefon}, {godziny}. "
                               + ZAKAZANE)),
])
B_GLOS = obj("glos", "Voice aside", summary="Voice aside: {{fields.tekst}}", fields=[
    md("tekst", "Tekst", hint="Jedna myśl, 1–3 zdania. Kursywa w kolorze rdzy na piasku. Znaczniki jak w tekście akapitu."),
])
B_LISTA = obj("lista", "Lista", summary="Lista: {{fields.naglowek}}", fields=[
    s("naglowek", "Zdanie nad listą"),
    lst("punkty", "Punkty", field=t("punkt", "Punkt"), label_singular="Punkt", collapsed=False),
    b("numerowana", "Lista numerowana", False),
])
B_ZASADY = obj("zasady", "Zasady (nagłówek H3, lid H3, tekst)", summary="Zasady", fields=[
    lst("zasady", "Zasady", summary="{{fields.naglowek}}", label_singular="Zasada", fields=[
        s("naglowek", "Zasada (nagłówek H3)", hint="Bez numeru, szablon go dopisuje."),
        t("lid", "Lid H3"),
        t("tekst", "Tekst akapitu"),
    ]),
])
B_CYTAT = obj("cytat", "Karta cytatu", summary="Karta cytatu: {{fields.etykieta}}", hint=(
    "Przykładowy dialog mamy z Arthurem zawsze ma etykietę „Przykład rozmowy”, bo jest wymyślony. "
    "Nigdy fragment prawdziwej rozmowy z mamą."), fields=[
    s("etykieta", "Etykieta nad kartą", default="Przykład rozmowy",
      hint="Dialog z Arthurem zawsze z etykietą „Przykład rozmowy”. Przy cytacie córki może być „Przykład” albo pusta."),
    t("wstep", "Zdanie wstępu w karcie"),
    lst("repliki", "Kwestie", summary="{{fields.kto}}: {{fields.kwestia}}", label_singular="Kwestia", fields=[
        s("kto", "Kto mówi", hint="Mama, Arthur albo Ty. Puste pole = sam cytat."),
        t("kwestia", "Kwestia", hint="Bez cudzysłowu, szablon go dodaje."),
    ]),
    b("widoczny", "Pokaż kartę", True),
])
B_CENNIK = obj("cennik", "Karty ceny", summary="Karty ceny (ceny w Elementach wspólnych)", fields=[
    {"label": "Pakiety", "name": "info", "widget": "hidden", "required": False},
])
B_LINK = obj("link", "Link wewnętrzny", summary="Link wewnętrzny: {{fields.tekst}}", fields=[
    s("tekst", "Tekst linku", required=True,
      hint="Nazwa strony albo rozdziału, do którego prowadzi (jeden temat, jedna nazwa). Przed nim stoi „Więcej:”."),
    adres_z_listy(),
    b("aktywny", "Link aktywny", True, hint="Wyłącz, dopóki strona docelowa nie istnieje."),
])
B_WEZWANIE = obj("wezwanie", "Przycisk CTA", summary="Przycisk CTA: {{fields.rodzaj}}", fields=[
    sel("rodzaj", "Który przycisk", [
        {"label": "Porozmawiaj z Arthurem (okienko z formularzem rozmowy)", "value": "glowne"},
        {"label": "Umów mamie próbne arthurozmowy (zamówienie)", "value": "zakupowe"},
        {"label": "Napisz do nas (okienko z formularzem kontaktu)", "value": "napisz"},
    ], default="glowne", required=True, hint="Teksty przycisków są w Elementach wspólnych."),
    b("objasnienie", "Pokaż objaśnienie pod przyciskiem („Porozmawiaj z Arthurem” albo zamówienie)", False),
])
B_PYTANIA = obj("pytania", "Karty pytań (strona Pytania)", summary="Karty pytań", fields=[
    faq_rel(label="Pytania z listy, w kolejności"),
])
B_FAQ = obj("faq", "Akordeon FAQ (najczęstsze pytania)", summary="Akordeon FAQ", hint=(
    "Zwykle trzy pytania z listy. Pod akordeonem szablon dodaje link „Wszystkie pytania” do strony Pytania."), fields=[
    faq_rel(max_=3, label="Pytania z listy (zwykle trzy)"),
])

BLOKI = [B_TEKST, B_GLOS, B_LISTA, B_ZASADY, B_CYTAT, B_CENNIK, B_LINK, B_WEZWANIE, B_PYTANIA, B_FAQ]
BLOKI_KAMPANII = [x for x in BLOKI if x["name"] != "pytania"]

def bloki(wolny=False, typy=None):
    f = {"label": "Bloki, w kolejności wyświetlania", "name": "bloki", "widget": "list", "required": False,
         "collapsed": True, "typeKey": "typ", "types": typy or BLOKI, "label_singular": "Blok",
         "hint": ("Jeden blok = jeden moduł makiety. Moduły dodajesz, usuwasz i przeciągasz, aby zmienić kolejność. "
                 "Pusty moduł nie pokazuje się na stronie.")}
    return f

SCHEMATY = ["Organization", "WebSite", "WebPage", "Service", "Offer", "FAQPage", "HowTo",
            "AboutPage", "ContactPage", "Person", "BreadcrumbList"]

def tytul():
    return s("tytul", "Tytuł strony (title)", required=True, maxlength=70,
             hint="Najlepiej do 60 znaków, twarda granica 70. Google pokazuje około 580 px.",
             pattern=["^.{10,70}$", "10–70 znaków"])

def opis():
    return t("opis", "Opis w wynikach (meta description)", maxlength=160,
             hint="110–155 znaków. Pierwsze zdanie samo mówi, o czym jest strona (Google i AI). Bez Entera.",
             pattern=["^([^\\n]{110,160})?$", "110–160 znaków, bez Entera"])

def obraz_og():
    return obj("obraz_og", "Obraz do udostępniania (1200 × 630)", fields=[
        img("plik", "Plik JPG", "og"),
        s("alt", "Tekst alternatywny", maxlength=125),
    ])

def data_aktualizacji(required=True):
    return {"label": "Data aktualizacji", "name": "zaktualizowano", "widget": "datetime", "required": required,
            "format": "YYYY-MM-DD", "date_format": "YYYY-MM-DD", "time_format": False,
            "hint": "Zmieniaj przy każdej zmianie treści. Autor i data trafiają do danych strukturalnych."}

def wejscie_pola(szablon, wolny=False):
    if szablon == "glowna":
        hero = zdjecie("Zdjęcie wejścia", "Wejście strony głównej: plik 21:9 i osobny kadr 4:3 na telefon.", telefon=True)
    else:
        hero = zdjecie("Zdjęcie wejścia", "Wejście podstrony: kwadrat 1:1 (1200 × 1200).")
    pola = [
        t("h1", "Nagłówek H1", required=True,
          hint="Jeden na stronę. Korzyść mamy w nagłówku (dominanta). Bez Entera. " + ZAKAZANE),
        hero,
        lid("Lid H1 (kursywa pod nagłówkiem)"),
    ]
    if szablon == "blad":
        pola.append(obj("przycisk_powrotu", "Przycisk powrotu", fields=[s("tekst", "Tekst"), adres_z_listy()]))
    pola += [bloki(wolny, BLOKI_KAMPANII if wolny else None), etykieta(), kotwica()]
    return pola

def sekcje_pola(wolny=False):
    pola = [
        t("h2", "Nagłówek H2", pattern=["^[^\\n]*$", "Bez Entera"],
          hint="Jedno pełne zdanie, które samo odpowiada na pytanie rozdziału (cytowalne przez AI). Bez Entera. " + ZAKAZANE),
        zdjecie("Zdjęcie rozdziału", "Zdjęcie w rozdziale: 4:3 (1200 × 900) na telefon i 3:4 (900 × 1200) na komputer.", komputer=True),
        lid("Lid H2 (kursywa pod nagłówkiem)"),
        bloki(wolny, BLOKI_KAMPANII if wolny else None),
        etykieta(), ton(), kotwica(),
    ]
    f = lst("sekcje", "Rozdziały strony", summary="{{fields.etykieta}} · {{fields.h2}}", fields=pola,
            label_singular="Rozdział", thumbnail="zdjecie.plik",
            hint=("Kolejność rozdziałów = kolejność na stronie. Rozdziały dodajesz, usuwasz i przeciągasz. "
                  "Pusty rozdział nie pokazuje się na stronie."))
    return f

# ---------------------------------------------------------------- strony z menu

def pola_strony(szablon):
    blad = szablon == "blad"
    seo = obj("seo", "Wyszukiwarki (SEO)", fields=[
        tytul(), opis(), obraz_og(), data_aktualizacji(),
        s("autor", "Autor strony", default="Piotr Jaworski"),
        s("adres", "Adres strony", required=True, readonly=True,
          pattern=["^/[a-z0-9/-]*$", "Ścieżka od /, małe litery bez polskich znaków"]),
        sel("schemat", "Dane strukturalne (JSON-LD)", SCHEMATY, multiple=True, readonly=True),
        b("indeksuj", "Pokazuj w wyszukiwarkach", True, readonly=True),
    ])
    geo = obj("geo", "Streszczenie dla AI (GEO)", fields=[
        t("streszczenie", "Streszczenie strony",
          hint="2–5 zdań faktów z tej strony, w trzeciej osobie. Trafia do llms.txt."),
    ])
    pola = [
        obj("strona", "Nazwa strony", collapsed=False, fields=[
            s("nazwa", "Nazwa strony", required=True,
              hint="Zmieniasz ją tylko tutaj: ta nazwa stoi nad H1 (wielkimi literami), w menu, w stopce i na liście stron "
                   "w panelu. Linki wewnętrzne do tej strony mają brzmieć tak samo; sprawdzenie treści wskaże te do poprawienia."),
            {"label": "Szablon", "name": "szablon", "widget": "hidden", "default": szablon},
        ]),
        obj("wejscie", "Wejście (H1, zdjęcie, lid, bloki)", collapsed=False, fields=wejscie_pola(szablon)),
    ]
    if blad:
        pola.append({"label": "Rozdziały", "name": "sekcje", "widget": "hidden", "default": []})
    else:
        pola.append(sekcje_pola())
    pola += [seo, geo]
    return pola

STRONY = [
    ("strona-glowna", "Jej sprawy (strona główna)", "glowna", "/"),
    ("o-nas", "O nas", "podstrona", "/o-nas"),
    ("jak-dziala-arthur", "Jak działa Arthur", "podstrona", "/jak-dziala-arthur"),
    ("sezony", "Sezony", "podstrona", "/sezony"),
    ("jak-korzystac", "Jak korzystać", "podstrona", "/jak-korzystac"),
    ("przedstaw-arthura-mamie", "Przedstaw Arthura mamie", "podstrona", "/przedstaw-arthura-mamie"),
    ("czego-nie-obiecujemy", "Czego nie obiecujemy", "podstrona", "/czego-nie-obiecujemy"),
    ("bezpieczenstwo", "Bezpieczeństwo", "podstrona", "/bezpieczenstwo"),
    ("pytania", "Pytania", "podstrona", "/pytania"),
    ("kontakt", "Kontakt", "podstrona", "/kontakt"),
    ("404", "Strona błędu (404)", "blad", "/404"),
]
# W lewej kolumnie panelu strony stoją pod nazwami z ich plików (zmiana nazwy na stronie zmienia też tę listę).
STRONY_W_PANELU = [(n, (STRONY_TRESC[n]["strona"]["nazwa"] if n in STRONY_TRESC else l)
                    + (" (strona główna)" if sz == "glowna" else ""), sz, adres) for n, l, sz, adres in STRONY]

# ---------------------------------------------------------------- strony kampanii

POLA_KAMPANII = [
    s("nazwa_robocza", "Nazwa robocza", required=True,
      hint="Widać ją tylko w panelu, np. „Google Ads · listopad · rozmowy o książkach”."),
    s("adres", "Adres strony", required=True,
      hint="Część adresu po arthurozmowy.pl/, np. mama-ma-swoje-sprawy. Po starcie kampanii go nie zmieniaj, "
           "bo prowadzą na niego reklamy. Nie może powtarzać adresu innej strony.",
      pattern=["^[a-z0-9]+(-[a-z0-9]+)*$", "Małe litery bez polskich znaków, cyfry i łącznik"]),
    obj("strona", "Nazwa strony i układ wejścia", collapsed=False, fields=[
        s("nazwa", "Nazwa nad H1", hint="Wielkimi literami nad nagłówkiem. Puste pole = bez nazwy."),
        sel("szablon", "Układ wejścia", [
            {"label": "Zdjęcie 1:1 obok nagłówka (jak podstrony)", "value": "podstrona"},
            {"label": "Zdjęcie 21:9 od krawędzi do krawędzi (jak strona główna)", "value": "glowna"},
        ], default="podstrona", required=True),
    ]),
    obj("wejscie", "Wejście (H1, zdjęcie, lid, bloki)", collapsed=False, fields=[
        t("h1", "Nagłówek H1", required=True,
          hint="Jeden na stronę. Korzyść mamy w nagłówku (dominanta). Bez Entera. " + ZAKAZANE),
        zdjecie("Zdjęcie wejścia", "Układ „jak podstrony”: kwadrat 1:1 (1200 × 1200). Układ „jak strona główna”: plik 21:9 i kadr 4:3 na telefon.",
                telefon=True),
        lid("Lid H1 (kursywa pod nagłówkiem)"),
        bloki(True, BLOKI_KAMPANII),
    ]),
    sekcje_pola(wolny=True),
    obj("seo", "Wyszukiwarki i udostępnianie", fields=[
        tytul(), opis(), obraz_og(), data_aktualizacji(required=False),
        s("autor", "Autor strony", default="Piotr Jaworski"),
        b("indeksuj", "Pokazuj w wyszukiwarkach", False,
          hint="Zwykle wyłączone: strona kampanii jest dla osób z reklamy. Strony kampanii nie trafiają do mapy strony ani do llms.txt."),
    ]),
]

# ---------------------------------------------------------------- baza pytań

POLA_BAZY = [lst("pytania", "Pytania i odpowiedzi", summary="{{fields.pytanie}}", collapsed=True,
                 label_singular="Pytanie", fields=[
    s("pytanie", "Pytanie", required=True, hint="Tak, jak zadałaby je córka."),
    md("odpowiedz", "Odpowiedź", required=True,
       hint="Pierwsze zdanie zawiera całą odpowiedź (GEO). " + ZAKAZANE),
    obj("link", "Link pod odpowiedzią", fields=[
        s("tekst", "Tekst linku", hint="Nazwa strony albo rozdziału, do którego prowadzi."),
        adres_z_listy(),
    ]),
    s("id", "Identyfikator", required=True,
      hint="Nadajesz go raz, przy nowym pytaniu: małe litery i łącznik. Potem go nie zmieniaj, bo po nim strony wybierają pytania.",
      pattern=["^[a-z0-9-]+$", "Tylko a–z, cyfry i łącznik"]),
])]

# ---------------------------------------------------------------- elementy wspólne

def okno_pola(kontakt=False):
    if kontakt:
        # Bez pola telefonu: na wiadomości odpowiada e-mailem asystent AI arthurozmów (oferta z 17.12.2026).
        pola = [s("tytul", "Tytuł"), t("wstep", "Wstęp"), s("pole_imie", "Pole: imię"), s("pole_email", "Pole: e-mail"),
                s("pole_wiadomosc", "Pole: wiadomość"), s("przycisk", "Przycisk")]
    else:
        pola = [s("tytul", "Tytuł"), t("wstep", "Wstęp"),
                s("pole_imie", "Pole: imię", hint="Arthur zwraca się do tej osoby po imieniu."),
                s("pole_numer", "Pole: numer"),
                s("pole_email", "Pole: e-mail", hint="Na ten adres po rozmowie idzie link do zamówienia i najwyżej dwa przypomnienia (po 3 i po 5 dniach)."),
                s("pytanie_kiedy", "Pytanie o porę"), s("opcja_teraz", "Opcja: teraz"), s("opcja_termin", "Opcja: termin"),
                s("pole_data", "Pole: data"), s("pole_godzina", "Pole: godzina"), s("przycisk", "Przycisk")]
    pola += [t("potwierdzenie", "Potwierdzenie"), t("blad", "Komunikat błędu"),
             t("zgoda", "Zgoda i informacja RODO" if kontakt else "Zgoda na telefon i e-mail (pole wyboru, obowiązkowe)",
               hint="Zmieniamy tylko razem z polityką prywatności." if kontakt else
               "Warunek rozmowy: telefon od Arthura, a po rozmowie e-mail z linkiem do zamówienia i najwyżej dwa przypomnienia "
               "(Oferta, rozdz. 3.8 i 11.9). Zmieniamy tylko razem z polityką prywatności.")]
    if not kontakt:
        pola.append(t("zgoda_oferta", "Osobna zgoda na informacje o ofercie (pole wyboru, nieobowiązkowe)",
                      hint="Marketing bezpośredni: osobne pole, niezaznaczone z góry (Oferta, rozdz. 11.9). Zmieniamy tylko razem z polityką prywatności."))
    return pola

def lista_linkow(name, label, summary="{{fields.tekst}} → {{fields.adres}}", hint=None, adres_readonly=False, **kw):
    adres = s("adres", "Adres", readonly=True) if adres_readonly else s("adres", "Adres")
    return lst(name, label, summary=summary, hint=hint, fields=[s("tekst", "Tekst"), adres], **kw)

WEZWANIA = [{"label": "Porozmawiaj z Arthurem", "value": "glowne"},
            {"label": "Umów mamie próbne arthurozmowy", "value": "zakupowe"},
            {"label": "Napisz do nas", "value": "napisz"}]

def data_dnia(name, label, hint=None, required=False):
    f = {"label": label, "name": name, "widget": "datetime", "required": required,
         "format": "YYYY-MM-DD", "date_format": "YYYY-MM-DD", "time_format": False}
    if hint: f["hint"] = hint
    return f

POLA_WSPOLNE = [
    obj("ogloszenie", "Ogłoszenie na witrynie", hint=(
        "Kartka w prawym dolnym rogu (na telefonie nad paskiem „Porozmawiaj z Arthurem”). Pokazuje się dopiero po "
        "decyzji w okienku zgód i po pierwszym przewinięciu strony, w dniach od–do, raz na jedno ogłoszenie w danej "
        "przeglądarce. Nie na stronach prawnych, stronie błędu ani stronach kampanii. Bez pośpiechu i presji: "
        "żadnych „tylko dziś” ani liczników. " + ZAKAZANE), fields=[
        b("wlaczone", "Ogłoszenie włączone", hint="Wyłączone = nic się nie pokazuje, nawet w wybranych dniach."),
        sel("rodzaj", "Rodzaj (napis w belce)", [{"label": "Ogłoszenie (oferta, pora roku)", "value": "OGŁOSZENIE"},
                                                {"label": "Komunikat (informacja, np. przerwa świąteczna)", "value": "KOMUNIKAT"}],
            default="OGŁOSZENIE"),
        data_dnia("od", "Pierwszy dzień", hint="Puste = od razu po włączeniu."),
        data_dnia("do", "Ostatni dzień", hint="Wymagany: ogłoszenie zawsze ma datę końca."),
        s("naglowek", "Nagłówek", hint="Jedno zdanie, Bona Nova."),
        t("tekst", "Tekst", hint="Dwa, najwyżej trzy zdania. Znaczniki: {email}, {telefon}, {godziny}."),
        s("dopisek", "Dopisek pod perforacją", hint="Np. „do 6 stycznia 2027”."),
        s("przycisk", "Napis na przycisku", hint="Puste = zamiast przycisku stoi „Zamknij”."),
        adres_z_listy("adres", "Dokąd prowadzi przycisk"),
        s("zamknij", "Napis „Zamknij”"),
    ]),
    obj("pakiety", "Pakiety i ceny", hint=(
        "Jedno źródło cen: karty ceny na stronie głównej i na Jak korzystać, dane dla Google i llms.txt. "
        "Trzy pakiety, każdy z jedną ceną."), fields=[
        lst("lista", "Pakiety", summary="{{fields.cena}} zł · {{fields.rytm}}", label_singular="Pakiet",
            min=3, max=3, allow_add=False, allow_remove=False, fields=[
            s("nazwa", "Nazwa pakietu", hint="Małą literą, np. „pakiet optymalny”."),
            {"label": "Cena (zł z VAT, za 4 tygodnie)", "name": "cena", "widget": "number", "value_type": "int", "required": True},
            s("opis", "Rozmowy w 4 tygodniach (główna informacja, nad ceną)",
              hint="Z odmianą, np. „8 rozmów”."),
            s("rytm", "Rytm tygodnia (pod ceną)",
              hint="Np. „W każdym tygodniu 1 rozmowa pełna i 1 rozmowa podtrzymująca”. Liczby muszą się zgadzać z polami niżej."),
            {"label": "Rozmowy pełne w tygodniu", "name": "rozmowy_pelne", "widget": "number", "value_type": "int"},
            {"label": "Rozmowy podtrzymujące w tygodniu", "name": "rozmowy_podtrzymujace", "widget": "number", "value_type": "int"},
            b("polecany", "Pakiet proponowany na początek (ramka w rdzy)"),
        ]),
        s("okres", "Dopisek przy cenie"),
        s("dlugosc", "Długość rozmów (zdanie na każdej karcie ceny)", hint="Długość jednej rozmowy, nigdy suma minut."),
        s("waluta", "Waluta", readonly=True),
    ]),
    obj("wezwania", "Przyciski CTA", hint="Trzy przyciski witryny. Strony wybierają, który pokazać.", fields=[
        obj("glowne", "Porozmawiaj z Arthurem (otwiera okienko rozmowy)", fields=[
            s("przycisk", "Napis na przycisku"), t("dopisek", "Objaśnienie pod przyciskiem")]),
        obj("zakupowe", "Zamówienie", fields=[
            s("przycisk", "Napis na przycisku"),
            s("adres", "Adres zamówienia", hint="Dopóki zamówienia nie ma, przycisk jest nieaktywny."),
            t("dopisek", "Objaśnienie pod przyciskiem", hint="Druga linia wezwania z Księgi (rozdz. 18). Pokazuje się tylko w sekcji oferty i ceny, nigdy sama.")]),
        obj("napisz", "Napisz do nas (otwiera okienko kontaktu)", fields=[s("przycisk", "Napis na przycisku")]),
    ]),
    obj("okno_rozmowy", "Okienko „Porozmawiaj z Arthurem”", hint=(
        "Okienko jest nieaktywne do oceny skutków dla ochrony danych (Z6) i polityki prywatności."), fields=okno_pola()),
    obj("okno_kontaktu", "Okienko „Napisz do nas”", hint=(
        "Okienko jest nieaktywne do oceny skutków dla ochrony danych (Z6) i polityki prywatności."), fields=okno_pola(True)),
    obj("naglowek", "Belka i menu", hint=(
        "Od lewej: logo, przycisk Menu, linki, przycisk zamówienia i Panel klienta. Menu to jedna lista stron; "
        "rozdziały stoją pod stroną oglądaną albo wskazaną."), fields=[
        s("menu", "Napis na przycisku menu"),
        s("grupa_strony", "Napis nad listą stron"),
        s("grupa_rozdzialy", "Napis nad rozdziałami strony", hint="Szablon dopisuje nazwę strony, np. „Na stronie Jak działa Arthur”."),
        lista_linkow("linki", "Linki w belce (np. Cena, Kontakt)", allow_add=False, allow_remove=False),
        s("zakup", "Napis na przycisku zamówienia w belce"),
        s("panel_klienta", "Napis linku do panelu klienta"),
        b("przycisk_staly", "Przycisk „Porozmawiaj z Arthurem” przyklejony do dołu ekranu na telefonie", True),
    ]),
    obj("nawigacja", "Lista stron (menu i stopka)", hint=(
        "Kolejność stron w menu i stopce. Nazwę strony zmieniasz na samej stronie, w polu „Nazwa strony”: "
        "menu, stopka i linki biorą ją stamtąd."), fields=[
        lst("strony", "Kolejność stron w menu i stopce", summary="{{fields.adres}}", label_singular="Strona",
            allow_add=False, allow_remove=False, fields=[s("adres", "Adres strony", readonly=True)]),
        s("wszystkie_pytania", "Napis linku pod akordeonem pytań"),
        s("wiecej", "Słowo przed linkiem wewnętrznym", hint="Np. „Więcej:”. Po nim stoi nazwa strony albo rozdziału."),
    ]),
    obj("firma", "Dane firmy", hint="Znaczniki w tekstach: {firma}, {email}, {telefon}, {godziny}. Stąd biorą też stopka i dane dla Google.", fields=[
        s("nazwa", "Nazwa"), s("ulica", "Ulica i numer"), s("kod_pocztowy", "Kod pocztowy"),
        s("miejscowosc", "Miejscowość"), s("kraj", "Kraj (kod)"), s("nip", "NIP"),
        s("email", "E-mail"), s("telefon", "Telefon"),
        s("telefon_godziny", "Kiedy i kto odbiera telefon (znacznik {godziny})"),
        s("panel_klienta", "Adres panelu klienta"),
    ]),
    obj("stopka", "Stopka", fields=[
        sel("wezwania", "Przyciski CTA na górze stopki", WEZWANIA, multiple=True),
        s("prywatnosc", "Zdanie o plikach cookie"), s("prawa", "Linia praw autorskich i danych firmy"),
        lista_linkow("linki_prawne", "Linki prawne", summary="{{fields.tekst}}", adres_readonly=True,
                     allow_add=False, allow_remove=False),
        s("ustawienia_cookie", "Napis przycisku „Ustawienia plików cookie”",
          hint="Przycisk stoi za linkami prawnymi i otwiera okienko zgód, żeby można było zmienić decyzję."),
    ]),
    obj("zgody", "Okienko zgód (pliki cookie)", hint=(
        "Pokazuje się przy pierwszej wizycie i po przycisku „Ustawienia plików cookie” w stopce. "
        "„Zgadzam się” i „Nie zgadzam się” wyglądają tak samo, tak wymaga prawo. Trzy kategorie są stałe; "
        "nowy cel albo nowe narzędzie dodaje WITRYNA razem z opisem na stronie Pliki cookie."), fields=[
        s("tytul", "Tytuł okienka"),
        t("tekst", "Tekst okienka", hint=(
            "Kto zapisuje pliki cookie i po co, że bez zgody witryna działa tak samo i gdzie zmienić decyzję. "
            "Link: [Pliki cookie](/pliki-cookie). " + ZAKAZANE)),
        s("przycisk_zgoda", "Przycisk zgody na wszystkie"),
        s("przycisk_odmowa", "Przycisk odmowy"),
        s("przycisk_ustawienia", "Przycisk wyboru kategorii"),
        s("tytul_ustawien", "Tytuł wyboru kategorii"),
        s("niezbedne", "Kategoria 1: nazwa"),
        t("niezbedne_opis", "Kategoria 1: opis"),
        s("zawsze", "Dopisek przy kategorii 1"),
        s("statystyki", "Kategoria 2: nazwa"),
        t("statystyki_opis", "Kategoria 2: opis (Google Analytics)"),
        s("reklamy", "Kategoria 3: nazwa"),
        t("reklamy_opis", "Kategoria 3: opis (Google Ads, Meta)"),
        s("przycisk_zapisz", "Przycisk zapisu wyboru"),
    ]),
    obj("pomiar", "Pomiar i reklama", hint=(
        "Pola zaczną działać po podłączeniu pomiaru przed startem; do tego czasu zostają puste. Działają tylko na witrynie, "
        "nie w podglądzie. GA4 oraz piksele Google Ads i Meta ustawia się w GTM i uruchamiają się dopiero po zgodzie "
        "w okienku zgód. Licznik bez cookies działa bez zgody."), fields=[
        s("gtm", "Kontener GTM", hint="Np. GTM-ABC1234.", pattern=["^(GTM-[A-Z0-9]+)?$", "Np. GTM-ABC1234"]),
        s("licznik_skrypt", "Adres skryptu licznika bez cookies", hint="Adres z panelu Plausible albo Umami."),
        s("licznik_id", "Identyfikator witryny w liczniku", hint="Tylko Umami; przy Plausible zostaje puste."),
    ]),
    obj("marka", "Marka", fields=[
        t("definicja", "Definicja arthurozmów",
          hint="Słowo w słowo to samo w odpowiedzi „Czym są arthurozmowy?”, w danych dla Google i w llms.txt."),
        obj("logo", "Logo", hint=(
            "Logo stoi w belce każdej strony (44 px wysokości), więc musi być lekkie: SVG z samymi kształtami liter, "
            "przycięty do liter, bez marginesów. Eksport z Canvy z gradientem wstawia do SVG obrazy PNG (kilka MB); "
            "taki plik WITRYNA przerabia na wektor. Sprawdzenie treści ostrzega przy pliku powyżej 200 KB."), fields=[
            img("plik", "Plik SVG", "marka"), s("alt", "Alt", hint="Nazwa, którą widać w logo, np. „arthurozmowy”.")]),
        s("nazwa", "Nazwa usługi", readonly=True),
        s("domena", "Domena", readonly=True), s("jezyk", "Język", readonly=True),
    ]),
    obj("autor", "Autor stron", fields=[s("imie_nazwisko", "Imię i nazwisko"), s("adres_strony", "Strona autora")]),
]

# ---------------------------------------------------------------- config

OPIS_STRON = ("Dziewięć stron z menu i strona błędu. Zmieniasz tu teksty, zdjęcia i wybór pytań; układ rozdziałów "
              "i bloków jest zablokowany. Zapis tworzy wersję roboczą z podglądem, a „Opublikuj” wysyła ją na witrynę.")
OPIS_KAMPANII = ("Strony pod konkretne reklamy, poza menu i mapą strony. Tu możesz dodawać, usuwać i przestawiać "
                 "rozdziały i bloki. Strona kampanii mówi o rozmowach, a nie o zdrowiu (ograniczenia reklam Google i Meta).")

config = {
    "backend": {
        "name": "github",
        "repo": "Potr-Arthur/arthurozmowy-pl",
        "branch": "main",
        # Link do podglądu wersji roboczej: status Netlify „netlify/arthurozmowy/deploy-preview”.
        "preview_context": "deploy-preview",
        # Logowanie: osobisty token GitHub (fine-grained, tylko to repozytorium; Contents i Pull requests:
        # read and write, Commit statuses: read). Worker logowania dodamy, gdy do redakcji dojdzie druga osoba.
        "commit_messages": {
            "create": "Treść: dodano {{collection}} „{{slug}}”",
            "update": "Treść: zmieniono {{collection}} „{{slug}}”",
            "delete": "Treść: usunięto {{collection}} „{{slug}}”",
            "uploadMedia": "Media: dodano „{{path}}”",
            "deleteMedia": "Media: usunięto „{{path}}”",
        },
    },
    # D1: zapis = wersja robocza (pull request z podglądem Netlify), „Opublikuj” scala ją z gałęzią main.
    "publish_mode": "preview",
    "app_title": "Redakcja arthurozmowy",
    "logo": {"src": "/images/marka/arthur-ikona-192.png"},
    # Adres witryny = adres, pod którym stoi panel (dziś adres tymczasowy, po starcie arthurozmowy.pl).
    # Zasoby: plik wgrany w bibliotece trafia do folderu zdjęć stron (logo i obrazy do udostępniania mają własne foldery w swoich polach).
    "media_folder": "public/images/strony",
    "public_folder": "/images/strony",
    # Wbudowany podgląd pokazuje surowe pola, a nie wygląd strony; podglądem jest wersja zbudowana przez Netlify.
    "editor": {"preview": False},
    "slug": {"encoding": "ascii", "clean_accents": True},
    "collections": [
        {"name": "strony", "label": "Strony", "label_singular": "Strona", "icon": "article",
         "description": OPIS_STRON,
         "files": [{"name": n, "label": l, "file": f"src/content/strony/{n}.yml", "format": "yml",
                    "preview_path": adres, "fields": pola_strony(sz)} for n, l, sz, adres in STRONY_W_PANELU]},
        {"name": "kampanie", "label": "Strony kampanii", "label_singular": "Strona kampanii", "icon": "campaign",
         "description": OPIS_KAMPANII,
         "folder": "src/content/kampanie", "extension": "yml", "format": "yml",
         "create": True, "delete": True,
         "identifier_field": "nazwa_robocza", "slug": "{{fields.adres}}",
         "summary": "{{fields.nazwa_robocza}} · /{{fields.adres}}",
         "preview_path": "/{{fields.adres}}",
         "fields": POLA_KAMPANII},
    ],
    "singletons": [
        {"name": "pytania", "label": "Pytania i odpowiedzi", "icon": "quiz",
         "file": "src/content/pytania/baza.yml", "format": "yml", "preview_path": "/pytania", "fields": POLA_BAZY},
        {"name": "wspolne", "label": "Elementy wspólne", "icon": "tune",
         "file": "src/content/ustawienia/witryna.yml", "format": "yml", "fields": POLA_WSPOLNE},
    ],
}

class NoAlias(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True

HEADER = """# Sveltia CMS · arthurozmowy.pl · konfiguracja redakcji
# PLIK GENEROWANY: zmiany wprowadzaj w narzedzia/generuj_config.py i uruchom go ponownie.
# Bez kotwic YAML, bo Sveltia czyta YAML ściśle. Bloki odpowiadają modułom makiety V2 (README, „Model treści”).
# Układ panelu: claude/CMS_panele_redakcji_v1.md. Listy adresów są zbudowane z plików treści.
"""

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(HEADER + yaml.dump(config, Dumper=NoAlias, sort_keys=False, allow_unicode=True, width=110),
               encoding="utf-8")
print(f"Zapisano {OUT.relative_to(ROOT)}")
