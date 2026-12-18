// arthurozmowy.pl · kolekcje treści Astro 5 (content layer)
// Schemat odpowiada polom z public/admin/config.yml (generowanym przez narzedzia/generuj_config.py).
// Zmiana pola w CMS wymaga zmiany tutaj i w generatorze konfiguracji.
//
// Model treści od makiety V2 (11.11.2026): strona = wejście + rozdziały. Wejście i każdy rozdział mają nagłówek,
// zdjęcie, lid i listę bloków w kolejności wyświetlania. Jeden typ bloku = jeden moduł makiety:
//   tekst     Tekst akapitu                         lista    lista punktów (numerowana albo nie)
//   glos      Voice aside                           zasady   zasady z nagłówkiem H3, lidem H3 i tekstem
//   cytat     Karta cytatu                          cennik   Karty ceny (pakiety z Ustawień)
//   link      Link wewnętrzny                       wezwanie Przycisk CTA (tekst z Ustawień)
//   pytania   karty pytań w rozdziale strony Pytania
//   faq       akordeon „Najczęstsze pytania” (3 pytania z bazy i przycisk „Wszystkie pytania”)
import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const ton = z.enum(['t1', 't2', 't3', 't4', 't5']);

// Sveltia zapisuje puste pole jako null (obiekt, np. zdjęcie rozdziału bez zdjęcia) albo pusty tekst,
// więc pola nieobowiązkowe przyjmują brak, null i pusty tekst, a pola z wartością domyślną także null.
const tak = (domyslnie: boolean) => z.boolean().nullish().transform((v) => v ?? domyslnie);
const lista = <T extends z.ZodTypeAny>(s: T) => z.array(s).nullish().transform((v) => v ?? []);

const zdjecie = z
  .object({
    widoczne: tak(true),
    // wejście podstrony 1:1 (1200 × 1200); rozdział 4:3 (1200 × 900), a na komputer także plik_komputer 3:4 (900 × 1200);
    // wejście strony głównej: plik 21:9 (komputer) i plik_telefon 4:3
    plik: z.string().nullish(),
    plik_telefon: z.string().nullish(),
    plik_komputer: z.string().nullish(),
    alt: z.string().nullish(),
  })
  .nullish();

const blokTekst = z.object({ typ: z.literal('tekst'), tekst: z.string().nullish() });
const blokGlos = z.object({ typ: z.literal('glos'), tekst: z.string().nullish() });
const blokLista = z.object({
  typ: z.literal('lista'),
  naglowek: z.string().nullish(),
  numerowana: tak(false),
  punkty: lista(z.string().nullish()),
});
const blokZasady = z.object({
  typ: z.literal('zasady'),
  zasady: lista(z.object({ naglowek: z.string().nullish(), lid: z.string().nullish(), tekst: z.string().nullish() })),
});
const blokCytat = z.object({
  typ: z.literal('cytat'),
  widoczny: tak(true),
  etykieta: z.string().nullish(),
  wstep: z.string().nullish(),
  repliki: lista(z.object({ kto: z.string().nullish(), kwestia: z.string().nullish() })),
});
const blokCennik = z.object({ typ: z.literal('cennik') });
const blokLink = z.object({
  typ: z.literal('link'),
  tekst: z.string().nullish(),
  adres: z.string().nullish(),
  aktywny: tak(true),
});
const blokWezwanie = z.object({
  typ: z.literal('wezwanie'),
  rodzaj: z.enum(['glowne', 'zakupowe', 'napisz']),
  objasnienie: tak(false),
});
const blokPytania = z.object({ typ: z.literal('pytania'), pytania: z.array(z.string()) });
const blokFaq = z.object({ typ: z.literal('faq'), pytania: lista(z.string()) });

// Pusty moduł (bez tekstu, bez punktów, bez kwestii) nie trafia na stronę: redaktor może go zostawić w panelu.
const pelny = (s?: string | null) => !!(s && s.trim());
const bezPustych = (b: any) => {
  if (b.typ === 'lista') b.punkty = b.punkty.filter(pelny);
  if (b.typ === 'zasady') b.zasady = b.zasady.filter((x: any) => pelny(x.naglowek) || pelny(x.lid) || pelny(x.tekst));
  if (b.typ === 'cytat') b.repliki = b.repliki.filter((r: any) => pelny(r.kwestia));
  return b;
};
const pusty = (b: any) =>
  ((b.typ === 'tekst' || b.typ === 'glos' || b.typ === 'link') && !pelny(b.tekst)) ||
  (b.typ === 'lista' && b.punkty.length === 0) ||
  (b.typ === 'zasady' && b.zasady.length === 0) ||
  (b.typ === 'cytat' && b.repliki.length === 0 && !pelny(b.wstep)) ||
  ((b.typ === 'faq' || b.typ === 'pytania') && b.pytania.length === 0);
const bloki = lista(
  z.discriminatedUnion('typ', [
    blokTekst, blokGlos, blokLista, blokZasady, blokCytat, blokCennik, blokLink, blokWezwanie, blokPytania, blokFaq,
  ]),
).transform((l) => l.map(bezPustych).filter((b) => !pusty(b)));

const sekcja = z.object({
  kotwica: z.string().regex(/^[a-z0-9-]*$/).nullish(),
  etykieta: z.string().nullish(),
  ton,
  h2: z.string().nullish(),
  zdjecie,
  lid: z.string().nullish(),
  bloki,
});

// Pusty rozdział (bez H2, lidu, widocznego zdjęcia i modułów) nie pokazuje się na stronie.
const niePusty = (s: any) =>
  pelny(s.h2) || pelny(s.lid) || s.bloki.length > 0 || !!(s.zdjecie && s.zdjecie.widoczne !== false && s.zdjecie.plik);

const wejscie = z.object({
  kotwica: z.string().nullish(),
  etykieta: z.string().nullish(),
  h1: z.string(),
  zdjecie,
  lid: z.string().nullish(),
  przycisk_powrotu: z.object({ tekst: z.string(), adres: z.string() }).nullish(),
  bloki,
});

const strony = defineCollection({
  loader: glob({ pattern: '*.yml', base: './src/content/strony' }),
  schema: z.object({
    strona: z.object({ nazwa: z.string(), szablon: z.enum(['glowna', 'podstrona', 'blad']) }),
    seo: z.object({
      adres: z.string().startsWith('/'),
      tytul: z.string().max(70),
      opis: z.string().max(160).nullish(),
      obraz_og: z.object({ plik: z.string().nullish(), alt: z.string().nullish() }).nullish(),
      schemat: lista(z.string()),
      indeksuj: z.boolean(),
      autor: z.string(),
      zaktualizowano: z.coerce.date(),
    }),
    geo: z.object({ streszczenie: z.string().nullish() }).nullish(),
    wejscie,
    sekcje: lista(sekcja).transform((l) => l.filter(niePusty)),
  }),
});

// Strony kampanii (od 19.11.2026): strony pod konkretne reklamy, poza menu, mapą strony i llms.txt.
// Te same moduły co strony z menu; układ rozdziałów i bloków ustala redaktor. Adres to pole „adres” bez ukośnika.
const kampanie = defineCollection({
  loader: glob({ pattern: '*.yml', base: './src/content/kampanie' }),
  schema: z.object({
    nazwa_robocza: z.string(),
    adres: z.string().regex(/^[a-z0-9]+(-[a-z0-9]+)*$/),
    strona: z.object({
      nazwa: z.string().nullish(),
      szablon: z.enum(['glowna', 'podstrona']).default('podstrona'),
    }),
    seo: z.object({
      tytul: z.string().max(70),
      opis: z.string().max(160).nullish(),
      obraz_og: z.object({ plik: z.string().nullish(), alt: z.string().nullish() }).nullish(),
      indeksuj: tak(false),
      autor: z.string().nullish(),
      zaktualizowano: z.coerce.date().nullish(),
    }),
    wejscie,
    sekcje: lista(sekcja).transform((l) => l.filter(niePusty)),
  }),
});

const pytaniaBaza = defineCollection({
  loader: glob({ pattern: '*.yml', base: './src/content/pytania' }),
  schema: z.object({
    pytania: z.array(
      z.object({
        id: z.string().regex(/^[a-z0-9-]+$/),
        pytanie: z.string(),
        odpowiedz: z.string(),
        link: z.object({ tekst: z.string().nullish(), adres: z.string().nullish() }).nullish(),
      }),
    ),
  }),
});

const linkNazwany = z.object({ tekst: z.string(), adres: z.string() });
const okno = z.record(z.string().nullish());

const ustawienia = defineCollection({
  loader: glob({ pattern: '*.yml', base: './src/content/ustawienia' }),
  schema: z.object({
    marka: z.object({
      nazwa: z.string(),
      domena: z.string().url(),
      jezyk: z.string(),
      definicja: z.string(),
      logo: z.object({ plik: z.string(), alt: z.string() }),
    }),
    naglowek: z.object({
      menu: z.string(),
      grupa_rozdzialy: z.string(),
      grupa_strony: z.string(),
      linki: lista(linkNazwany),
      zakup: z.string(),
      panel_klienta: z.string(),
      przycisk_staly: tak(true),
    }),
    // Lista stron daje kolejność menu i stopki; nazwę każdej strony szablon bierze z jej pliku (strona.nazwa).
    nawigacja: z.object({
      strony: z.array(z.object({ tekst: z.string().nullish(), adres: z.string() })),
      wszystkie_pytania: z.string(),
      wiecej: z.string(),
    }),
    wezwania: z.object({
      glowne: z.object({ przycisk: z.string(), adres: z.string().nullish(), dopisek: z.string().nullish() }),
      zakupowe: z.object({ przycisk: z.string(), adres: z.string(), dopisek: z.string().nullish() }),
      napisz: z.object({ przycisk: z.string() }),
    }),
    okno_kontaktu: okno,
    pakiety: z.object({
      waluta: z.string(),
      okres: z.string(),
      dlugosc: z.string(),
      lista: z.array(
        z.object({
          cena: z.number(),
          rozmowy_pelne: z.number(),
          rozmowy_podtrzymujace: z.number(),
          opis: z.string(),
          rytm: z.string(),
          nazwa: z.string().nullish(),
          polecany: z.boolean().nullish(),
        }),
      ),
    }),
    firma: z.object({
      nazwa: z.string(),
      ulica: z.string(),
      kod_pocztowy: z.string(),
      miejscowosc: z.string(),
      kraj: z.string(),
      nip: z.string(),
      email: z.string(),
      telefon: z.string(),
      telefon_godziny: z.string(),
      panel_klienta: z.string(),
    }),
    autor: z.object({ imie_nazwisko: z.string(), adres_strony: z.string() }),
    stopka: z.object({
      wezwania: lista(z.enum(['glowne', 'zakupowe', 'napisz'])),
      prywatnosc: z.string(),
      prawa: z.string(),
      linki_prawne: z.array(linkNazwany),
      ustawienia_cookie: z.string().nullish(),
    }),
    // Okienko zgód na pliki cookie (19.11.2026): teksty; kategorie i Consent Mode v2 są w kodzie (src/lib/zgody.ts).
    zgody: z.record(z.string().nullish()).nullish(),
    // Ogłoszenie na witrynie (11.12.2026): wyłączone albo bez nagłówka, tekstu i daty końca = nic się nie pokazuje.
    ogloszenie: z
      .object({
        wlaczone: z.boolean().nullish(),
        rodzaj: z.string().nullish(),
        od: z.union([z.string(), z.date()]).nullish(),
        do: z.union([z.string(), z.date()]).nullish(),
        naglowek: z.string().nullish(),
        tekst: z.string().nullish(),
        dopisek: z.string().nullish(),
        przycisk: z.string().nullish(),
        adres: z.string().nullish(),
        zamknij: z.string().nullish(),
      })
      .nullish(),
    // Pomiar i reklama (19.11.2026): puste pola = nic się nie ładuje.
    pomiar: z
      .object({
        gtm: z.string().nullish(),
        licznik_skrypt: z.string().nullish(),
        licznik_id: z.string().nullish(),
      })
      .nullish(),
  }),
});

export const collections = { strony, kampanie, pytania: pytaniaBaza, ustawienia };
