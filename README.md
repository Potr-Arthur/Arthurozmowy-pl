# arthurozmowy.pl · treści pod Astro, Netlify i Sveltia CMS

## Budowa witryny (WITRYNA)

- **Astro 5**: strony buduje `src/components/Strona.astro` z plików w `src/content/`, wygląd jest w `src/styles/witryna.css`. Szablony są w modelu blokowym makiety V2: jeden typ bloku to jeden komponent w `src/components/bloki/`.
- **Netlify** buduje poleceniem z `netlify.toml`: konfiguracja panelu, sprawdzenie treści (błąd zatrzymuje publikację), pliki pochodne (JSON-LD, `llms.txt`, mapa strony), Astro. Podgląd wersji roboczej z panelu buduje się także przy błędzie, a wynik sprawdzenia pokazuje na stronie `/sprawdzenie` i w plakietce na każdej stronie podglądu.
- **Adres tymczasowy:** każda strona ma `noindex`, nagłówek `X-Robots-Tag` i `robots.txt` blokujący roboty. Przy starcie na arthurozmowy.pl: zmienna `PUBLIKACJA=tak` na Netlify (włącza docelowy `narzedzia/robots-docelowy.txt` i indeksowanie) i usunięcie bloku `X-Robots-Tag` z `netlify.toml`.
- **Formularze** (okienka „Porozmawiaj z Arthurem” i „Napisz do nas”) są nieaktywne do oceny skutków dla ochrony danych (Z6). `/regulamin-uslugi`, `/prywatnosc`, `/regulamin-strony` i `/pliki-cookie` pokazują pełne teksty z `src/prawne/` (kopie dokumentów projektu `claude/Regulamin_uslugi_v1.md`, `claude/Polityka_prywatnosci_v1.md`, `claude/Regulamin_strony_v1.md` i `claude/Pliki_cookie_v1.md`, zmieniane razem z nimi).
- **Czcionki** (Bona Nova i IBM Plex Sans) pobiera Astro przy budowaniu i serwuje z naszego serwera (`experimental.fonts` w `astro.config.mjs`, komponent `<Font>` w `src/layouts/Uklad.astro`). Strona nie łączy się z Google Fonts. Nowe narzędzie, które łączy się z serwerem innej firmy, wymaga opisu na stronie Pliki cookie i w Polityce prywatności.
- **Okienko zgód na pliki cookie** (`src/components/Zgody.astro`, własne, decyzja z 19.11.2026): pokazuje się przy pierwszej wizycie i po przycisku „Ustawienia plików cookie” w stopce. Trzy kategorie: niezbędne, statystyki (GA4), reklamy (Google Ads i Meta). Skrypt w `<head>` ustawia Consent Mode v2 na „brak zgody”, zanim ruszy GTM, a wybór z okienka zapisuje w przeglądarce na rok (`src/lib/zgody.ts`). Teksty są w panelu, w Elementach wspólnych. GTM i licznik bez cookies ładują się tylko na produkcji, gdy ich pola w Pomiarze nie są puste.
- **Ogłoszenie na witrynie** (`src/components/Ogloszenie.astro`, decyzja z 11.12.2026, Księga rozdz. 17, „Trzy miejsca”): kartka w rodzinie kreatora i Panelu klienta (belka z atramentu, rodzaj w jajku, przycisk 6 px) w prawym dolnym rogu, na telefonie nad paskiem „Porozmawiaj z Arthurem”, bez przyciemniania strony. Pokazuje się dopiero po decyzji w okienku zgód (zdarzenie `zgody:zapisane`) i po pierwszym przewinięciu, w dniach od–do, raz na jedno ogłoszenie w przeglądarce (`localStorage`, klucz `arthurozmowy-ogloszenie`); zamyka się krzyżykiem, „Zamknij” i Esc. Tylko na stronach z menu, nie na stronach prawnych, stronie błędu i stronach kampanii. Teksty i daty: Elementy wspólne › Ogłoszenie na witrynie; wyłączone = nic nie powstaje.
- **Redakcja `/admin`** (Sveltia CMS 0.259.0): układ paneli opisuje dokument projektu `claude/CMS_panele_redakcji_v1.md`. Zapis tworzy wersję roboczą (pull request z podglądem Netlify), a „Opublikuj” wysyła ją na witrynę. Logowanie osobistym tokenem GitHub (fine-grained, tylko to repozytorium; Contents i Pull requests: read and write, Commit statuses: read).
- **Budowanie kontrolne** na GitHubie (`.github/workflows/podglad.yml`) robi to samo co Netlify i odkłada log i zbudowaną stronę na gałąź `podglad-wynik`.

Treści w tym repozytorium są w stanie z 3.12.2026 (makieta V2, stały termin rozmów o dowolnej porze, pakiety liczone tygodniami, poufność rozmów bez raportów i dwa alerty dla córki, strona Sezony, swobodny układ modułów w panelu). Repozytorium jest jedynym źródłem kodu i treści witryny; w projekcie nie ma jego kopii. Wszystkie teksty witryny są rozpisane na pliki stron i na pola, które redaktor zmienia w Sveltia CMS. Strony, ich rozdziały i nazwy pokazuje dokument projektu `claude/Mapa_witryny_v1.md`, a moduły makiety i zadania dla szablonów `claude/Przekazanie_WITRYNA.md`.

## Co jest w repozytorium (część treści)

```
src/content/
  strony/                 11 plików, po jednym na stronę (treść, SEO, GEO, zdjęcia, bloki)
    strona-glowna.yml (Arthurozmowy – rozmowy z Arthurem)  o-nas.yml  jak-dziala-arthur.yml  sezony.yml
    jak-korzystac.yml  przedstaw-arthura-mamie.yml  czego-nie-obiecujemy.yml  bezpieczenstwo.yml  pytania.yml
    kontakt.yml  404.yml
  kampanie/               strony kampanii pod reklamy, poza menu, mapą strony i llms.txt (dodaje je redaktor)
  pytania/baza.yml        24 pytania i odpowiedzi, jedno źródło dla strony Pytania i akordeonów
  ustawienia/witryna.yml  belka górna, kolejność stron, przyciski CTA, dwa okienka, pakiety, dane firmy, stopka, okienko zgód, ogłoszenie, pomiar
src/content.config.ts     schemat kolekcji Astro 5
public/images/strony/     22 zdjęcia stron (23 pliki: wejście strony głównej ma dwa kadry)
public/images/og/         3 obrazy do udostępniania (JPG 1200 × 630)
public/images/marka/      logo (SVG i PNG) i ikony 192 i 512 px do manifestu
public/admin/config.yml   konfiguracja Sveltia, generowana skryptem
public/llms.txt           streszczenie witryny dla modeli AI (generowane)
public/llms-full.txt      pełne teksty widocznych stron bez zaślepek (generowane)
public/sitemap-index.xml  mapa strony i sitemap-0.xml z adresami stron z menu (generowane)
narzedzia/                trzy skrypty: konfiguracja CMS, sprawdzenie treści, pliki pochodne
docs/podglad/             tekst każdej strony w kolejności wyświetlania, z nazwą modułu i pola CMS
docs/mapa-pol.md          mapa: strona → rozdział → bloki → pola w CMS
docs/lista-grafik.md      pliki graficzne: miejsce, nazwa, alt, format, stan
docs/jsonld/              dane strukturalne każdej strony
```

Najprościej zacząć od `docs/podglad/`: tam widać każdą stronę tak, jak ją przeczyta córka, a przy każdym elemencie stoi nazwa modułu i ścieżka pola, np. `sekcje[3].bloki[1]`.

## Model treści (makieta V2)

Strona to **wejście** i **rozdziały**. Wejście i każdy rozdział mają nagłówek, zdjęcie, lid i listę **bloków** w kolejności wyświetlania. Jeden typ bloku to jeden moduł makiety, więc szablon potrzebuje jednego komponentu na typ. Pusty blok i pusty rozdział nie pokazują się na stronie (filtr w `src/content.config.ts`).

| Pole | Moduł makiety | Uwagi |
|---|---|---|
| `strona.nazwa` | Nazwa strony | wielkimi literami nad H1; ta sama nazwa w menu, stopce i linkach |
| `wejscie.h1`, `sekcje[].h2` | Nagłówek H1, Nagłówek H2 | jeden H1 na stronę; H2 to pełne zdanie |
| `wejscie.zdjecie`, `sekcje[].zdjecie` | Plik graficzny HERO, H1, H2 | `plik`, `plik_telefon` (tylko wejście strony głównej), `alt`, `widoczne` |
| `wejscie.lid`, `sekcje[].lid` | Lid H1, Lid H2 | jeden akapit kursywą |
| `sekcje[].kotwica`, `etykieta` | rozdział w menu („Na stronie …”) | puste `etykieta` albo `kotwica` = rozdziału nie ma w menu |
| `sekcje[].ton` | tło rozdziału | t1–t5; sąsiednie rozdziały mają różne tony |

| Typ bloku (`typ`) | Moduł makiety | Pola |
|---|---|---|
| `tekst` | Tekst akapitu | `tekst` (akapity oddzielone pustą linią) |
| `glos` | Voice aside | `tekst` |
| `lista` | lista w tekście | `naglowek`, `numerowana`, `punkty` |
| `zasady` | H3, Lid H3, Tekst akapitu | `zasady[]`: `naglowek`, `lid`, `tekst` (numer dopisuje szablon) |
| `cytat` | Karta cytatu | `widoczny`, `etykieta`, `wstep`, `repliki[]`: `kto` (Mama, Arthur, Ty albo puste), `kwestia` |
| `cennik` | Karty ceny | bez pól; pakiety z Ustawień: cena, `rytm`, `opis` i wspólne zdanie `pakiety.dlugosc` |
| `link` | Link wewnętrzny (tekst, nie przycisk; przed nazwą `nawigacja.wiecej`) | `tekst`, `adres`, `aktywny` |
| `wezwanie` | Przycisk CTA | `rodzaj`: `glowne`, `zakupowe` albo `napisz`; `objasnienie` (zdanie pod przyciskiem) |
| `pytania` | Karta pytania | `pytania[]` z bazy; tylko strona Pytania, karty stale rozwinięte |
| `faq` | FAQ (akordeon) | do 3 `pytania[]` z bazy (zwykle 3); pod akordeonem link „Wszystkie pytania” (bez „Więcej:”) → /pytania |

W tekstach działają znaczniki `{firma}`, `{email}`, `{telefon}` i `{godziny}` (dane z Ustawień → Dane firmy), pogrubienie `**…**` i linki `[tekst](/adres)`.

## Nawigacja i nazwy

- **Jeden temat, jedna nazwa, jedno miejsce.** Nazwa strony stoi tylko w pliku strony (`strona.nazwa`, w panelu „Nazwa strony”); menu, stopka i lista stron w panelu biorą ją stamtąd, a `nawigacja.strony` w Ustawieniach daje tylko kolejność. Linki wewnętrzne i rozdziały strony głównej nazywają stronę tak samo. Rozdział nazwany jak strona stoi tylko na stronie głównej i prowadzi do tej strony. Skrypt sprawdzający pilnuje tej zasady.
- **Strony (10):** Arthurozmowy – rozmowy z Arthurem (strona główna, adres `/`; do 19.11.2026 „Jej sprawy”), O nas, Jak działa Arthur, Sezony, Jak korzystać, Jak rozmawiać z mamą, Czego nie obiecujemy, Bezpieczeństwo, Pytania, Kontakt. Stare adresy `/jak-to-dziala`, `/jak-skorzystac`, `/regulamin` i adres `/jej-sprawy` mają przekierowania 301 w `netlify.toml`.
- **Belka górna:** logo, przycisk „Menu”, linki „Cena” (`/#cena`) i „Kontakt”, przycisk „Zamów online” (zamówienie) i „Panel klienta”. Menu to jedna lista: strony jako główny poziom, a rozdziały pod stroną oglądaną albo wskazaną.
- **Stopka:** trzy przyciski CTA, lista stron, zdanie o plikach cookie, dane firmy z adresem e-mail, cztery linki prawne i przycisk „Ustawienia plików cookie”.
- **Trzy przyciski CTA** stoją raz, w Ustawieniach: „Porozmawiaj z Arthurem” (okienko z formularzem rozmowy), „Umów mamie próbne arthurozmowy” (zamówienie) i „Napisz do nas” (okienko z formularzem kontaktu). Oba okienka włączamy po ocenie skutków dla ochrony danych (Z6).

## Jak redaktor pracuje w CMS

| Panel w CMS | Plik | Co redaktor zmienia |
|---|---|---|
| Strony | `src/content/strony/*.yml` | wejście, rozdziały i bloki (treść i układ), SEO, streszczenie dla AI; adres, dane strukturalne i „Pokazuj w wyszukiwarkach” są zablokowane |
| Strony kampanii | `src/content/kampanie/*.yml` | strony pod reklamy: dodaje je, układa z tych samych bloków i usuwa |
| Pytania i odpowiedzi | `src/content/pytania/baza.yml` | treść pytań, odpowiedzi i linków pod nimi |
| Elementy wspólne | `src/content/ustawienia/witryna.yml` | ogłoszenie na witrynie, pakiety i ceny, przyciski CTA, okienka, belka, kolejność stron, dane firmy, stopka, okienko zgód, pomiar, marka |

Na każdej stronie redaktor zmienia treść, dodaje, usuwa i przestawia rozdziały i bloki (decyzja D2 z 3.12.2026), ukrywa zdjęcie albo kartę cytatu i wybiera pytania do akordeonu. Karty pytań są tylko na stronie Pytania. Adresy linków wybiera z listy stron i rozdziałów, którą `generuj_config.py` buduje z plików treści. Zmiana ceny w Elementach wspólnych zmienia karty ceny na obu stronach, dane strukturalne i `llms.txt`. Zapis w panelu usuwa z pliku komentarze YAML i układa pola w kolejności panelu.

## SEO i GEO

- **Adres** (`seo.adres`): małe litery bez polskich znaków. Zmiana adresu wymaga przekierowania 301 w `netlify.toml`.
- **Tytuł** (`seo.tytul`): najlepiej do 60 znaków, twarda granica 70. **Opis** (`seo.opis`): 110–155 znaków.
- **Nagłówki:** jeden H1 na stronę, H2 w każdym rozdziale, zasady i pytania jako H3.
- **Dane strukturalne** (`seo.schemat`): JSON-LD powstaje w `docs/jsonld/`. FAQPage stoi tylko na stronie Pytania, HowTo na stronie Jak rozmawiać z mamą (siedem kroków), AboutPage i Person na O nas, ContactPage na Kontakcie, a Organization, WebSite i Service z trzema ofertami na stronie głównej. Autor i data aktualizacji (`seo.autor`, `seo.zaktualizowano`) trafiają do danych strukturalnych.
- **Definicja arthurozmów** stoi słowo w słowo tak samo w Ustawieniach, w odpowiedzi „Czym są arthurozmowy?”, w JSON-LD i w `llms.txt`. Skrypt sprawdzający pilnuje tej zgodności.
- `geo.streszczenie` to kilka zdań faktów z danej strony w trzeciej osobie; trafia do `llms.txt`. Strona z zaślepkami (dziś O nas) nie trafia do `llms-full.txt`.

## Zdjęcia

Jedyna lista zdjęć to `docs/lista-grafik.md` (generowana z plików stron) i jej odpowiednik w Notion.

- **Zasada:** strona główna ma 4 zdjęcia (wejście i 3 w rozdziałach), każda podstrona 2 (wejście i 1 w rozdziale), strona 404 żadnego. Razem 22 zdjęcia.
- **Gdzie trafia plik:** zdjęcie wgrane w panelu, w polu zdjęcia albo w Zasobach, trafia do `public/images/strony/`.
- **Nazwy plików:** `arthurozmowy-{strona}-{treść}-{format}.webp` w `public/images/strony/`. Wejście strony głównej: `-21x9` i osobny kadr `-4x3` na telefon. Wejście podstrony: `-1x1` (1200 × 1200). Zdjęcie w rozdziale: `-4x3` (1200 × 900) na telefon i `-3x4` (900 × 1200) na komputer (pole `plik_komputer`). Nowa treść zdjęcia dostaje nową nazwę.
- **Układ (decyzje z 10.12.2026):** od 1000 px nazwa strony i H1 strony głównej stoją na biało na lewej części zdjęcia 21:9, z delikatnym przyciemnieniem z lewej; poniżej 1000 px pod zdjęciem. Na podstronach zdjęcie rozdziału z kadrem 3:4 stoi na komputerze pod H2 w lewej kolumnie (kolumny 1–4), a tekst w kolumnach 5–11; na telefonie najpierw zdjęcie 4:3, potem H2. Na stronie głównej zdjęcie rozdziału zostaje w kolumnie 5/12, na przemian z tekstem 7/12, a na komputerze w kadrze 3:4. Rozdział bez kadru 3:4 ma układ 7/12 i 5/12 z kadrem 4:3. W rozdziale ze zdjęciem na komputerze stoi w miejscu krótsza kolumna (H2 ze zdjęciem, samo zdjęcie albo tekst), a dłuższa się przesuwa, tak jak H2 w rozdziale bez zdjęcia. Krótsza kolumna wyższa niż ekran najpierw przewija się do swojego końca, a potem stoi.
- **Alt:** to, co naprawdę widać, słowami strony („mama”, „córka”, „rozmowa”). Jedno zdanie, 50–125 znaków. Nigdy „Arthur”, „arthurozmowy” ani „AI” przy zdjęciu człowieka.
- **Obróbka zdjęć:** każde zdjęcie przechodzi przez jeden prompt „Xiaomi – Huawei Style” z Księgi (rozdz. 17): retusz jak w kampanii premium, bez odmładzania.
- **Zdjęcie `arthurozmowy-o-nas-eksperci-4x3.webp` (i `-3x4`)** to zdjęcie robocze z modelami w roli ekspertów. Stoi tylko na stronie roboczej, z oznaczeniem „[zdjęcie przykładowe]” w tekście alternatywnym, obok przykładowych danych ekspertki. Nawias kwadratowy blokuje wyjście strony O nas na arthurozmowy.pl.
- Skrypt sprawdzający zgłasza błąd przy braku pliku widocznego zdjęcia, złym formacie w nazwie albo złych proporcjach pliku. Inna liczba zdjęć na stronie, brak zdjęcia wejścia i ten sam plik w dwóch miejscach tylko ostrzegają.

## Karta cytatu

Przykładowy dialog mamy z Arthurem ma zawsze etykietę „Przykład rozmowy”, bo jest wymyślony (skrypt tego pilnuje). W karcie nigdy nie stoi fragment prawdziwej rozmowy z mamą.

## Narzędzia

Uruchamiasz je z katalogu głównego repozytorium (Python 3 z biblioteką PyYAML).

```
python3 narzedzia/generuj_config.py
```

```
python3 narzedzia/sprawdz_tresci.py
```

```
python3 narzedzia/buduj_pochodne.py
```

`generuj_config.py` tworzy `public/admin/config.yml` (uruchamia się też przy każdym budowaniu, więc listy adresów w panelu są zawsze aktualne); model treści zmieniasz w skrypcie i w `src/content.config.ts`, nie w pliku wynikowym. `sprawdz_tresci.py` sprawdza, czy każde pole treści ma pole w CMS, długości tytułów i opisów, nagłówki, kotwice i linki, bloki, akordeony, słowa zakazane (z wyjątkiem „seniora” w cudzysłowie na O nas), pisownię „Arthur” i „arthurozmowy”, znaczniki, zgodność definicji i cen, zasadę „jeden temat, jedna nazwa”, zdjęcia, a na końcu wypisuje zaślepki. Z opcją `--podglad` zapisuje też stronę `public/sprawdzenie.html` i plakietkę dla podglądu wersji roboczej i nie zatrzymuje budowania. Sprawdza również strony kampanii (adres, słowa zakazane, bloki, zdjęcia). `buduj_pochodne.py` tworzy podglądy stron, mapę pól, JSON-LD, listę grafik, oba pliki dla AI i mapę strony.

Publikację zatrzymują: słowa zakazane, „Artur” bez „h”, linki do nieistniejących stron i kotwic, brak pliku widocznego zdjęcia, dialog z Arthurem bez etykiety „Przykład rozmowy” i błędy techniczne (nieznany typ bloku, rozjazd panelu i plików treści, nawigacji i stron). Pozostałe zasady tylko ostrzegają.

Stan na 3.12.2026: zero błędów, 2 zaślepki (dane ekspertki na stronie O nas), 2 uwagi (rozdziały „Cena” i „Porozmawiaj z Arthurem” na kilku stronach przy tym samym temacie).

## Zaślepki, które blokują publikację

| Gdzie | Czego brakuje | Kto decyduje |
|---|---|---|
| O nas · Nasza metoda | ekspertka: imię i nazwisko, specjalizacja, staż, jednostka naukowa, wspólne zdjęcie (Z1) | Ty |

## Stan prac przed startem

- Zamówienie („Umów mamie próbne arthurozmowy”, „Zamów online”) prowadzi do kreatora w Panelu klienta (`https://app.arthurozmowy.pl/umowa/`), a „Panel klienta” do logowania. Panel stoi na OVH w UE, w repozytorium `Potr-Arthur/arthurozmowy-panel`, i do startu jest za hasłem wersji roboczej. Inne linki zewnętrzne zostają nieaktywne (`dziala()` w `src/lib/tekst.ts`).
- Google Tag Manager ustawiamy w trybie podstawowym Consent Mode: tagi GA4, Google Ads i Meta uruchamiają się dopiero po zgodzie, tak jak opisuje strona Pliki cookie, pkt 4.
- Okienka „Porozmawiaj z Arthurem” i „Napisz do nas” włączamy po ocenie skutków dla ochrony danych (DPIA), bramce przed pierwszą rozmową z mamą.
- Rozstrzygnięte w Regulaminie usługi z 22.11.2026: płatność kartą przez Stripe, „Pożegnanie” rozliczane stawką dzienną (§ 30), zgoda mamy w pierwszej rozmowie (§ 9), numer Arthura od polskiego operatora VoIP, poufność rozmów (§ 14) i dwa alerty (§ 15). Kanałem rozmów jest telefon (decyzja z 17.11.2026).
- Licznik bez cookies: Plausible (serwery w UE). Okienko zgód zapisuje decyzję tylko w przeglądarce, bez serwerowego rejestru zgód, co opisuje DPIA.
- Nazwa firmy w dokumentach: „arthurozmowy Piotr Jaworski”. Piotr sprawdza jej zapis w CEIDG przed pierwszą sprzedażą.
