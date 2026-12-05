// Bramka echa przewodnika (static/v2/bramka.js): kiedy własny mikrofon i głos drugiej osoby trafiają do przewodnika.
// Uruchamiane przez testy/test_bramka.py:  node testy/bramka.mjs <ścieżka do bramka.js>
import { pathToFileURL } from "node:url";
const { utworzBramke, OGON_WLASNEGO_MS, OGON_DRUGIEJ_MS } = await import(pathToFileURL(process.argv[2]).href);

let bledy = 0;
const sprawdz = (opis, ok, szczegol) => { if (!ok) { bledy++; console.log("BŁĄD: " + opis + (szczegol ? " " + szczegol : "")); } };

// Sztuczny zegar: czas płynie tylko na polecenie.
function zegar() {
  let teraz = 0, nr = 0; const zad = new Map();
  return {
    ustaw: (f, ms) => { zad.set(++nr, { f, kiedy: teraz + ms }); return nr; },
    zdejmij: (id) => { zad.delete(id); },
    mija: (ms) => { teraz += ms; for (const [id, z] of [...zad]) if (z.kiedy <= teraz) { zad.delete(id); z.f(); } },
    oczekujacych: () => zad.size,
  };
}
function nowa() {
  const z = zegar(), zmiany = [], b = utworzBramke({ czasomierz: z, naZmiane: (s) => zmiany.push(s) });
  return { z, b, zmiany };
}

// 1. Na początku wszystko otwarte.
{
  const { b } = nowa();
  sprawdz("na początku oba wejścia otwarte", JSON.stringify(b.stan()) === JSON.stringify({ wlasny: true, drugi: true, mowi: false }));
}

// 2. Gdy przewodnik mówi, oba wejścia są zamknięte; po końcu otwierają się z ogonem (własne szybciej niż drugiej osoby).
{
  const { z, b, zmiany } = nowa();
  b.mowi(true);
  sprawdz("w trakcie mowy własny mikrofon zamknięty", !b.stan().wlasny);
  sprawdz("w trakcie mowy głos drugiej osoby zamknięty", !b.stan().drugi && b.stan().mowi);
  z.mija(60000);
  sprawdz("długa mowa nie otwiera wejść (żaden zegar nie biegnie)", !b.stan().wlasny && !b.stan().drugi && z.oczekujacych() === 0);
  b.mowi(false);
  sprawdz("tuż po końcu mowy wejścia nadal zamknięte (echo z głośnika)", !b.stan().wlasny && !b.stan().drugi && !b.stan().mowi);
  z.mija(OGON_WLASNEGO_MS - 1);
  sprawdz("tuż przed końcem ogonu własnego mikrofonu nadal zamknięty", !b.stan().wlasny);
  z.mija(1);
  sprawdz("po ogonie własny mikrofon otwarty", b.stan().wlasny);
  sprawdz("a głos drugiej osoby czeka jeszcze na swój, dłuższy ogon", !b.stan().drugi);
  z.mija(OGON_DRUGIEJ_MS - OGON_WLASNEGO_MS);
  sprawdz("po dłuższym ogonie otwarte oba", b.stan().wlasny && b.stan().drugi);
  sprawdz("ogon drugiej osoby jest dłuższy (echo wraca przez sieć)", OGON_DRUGIEJ_MS > OGON_WLASNEGO_MS);
  sprawdz("odbiorca dostał każdą zmianę raz (początek mowy, koniec mowy, dwa otwarcia)", zmiany.length === 4, JSON.stringify(zmiany));
}

// 3. Kolejna wypowiedź przewodnika w ogonie zamyka wejścia od nowa i anuluje stare zegary.
{
  const { z, b } = nowa();
  b.mowi(true); b.mowi(false); z.mija(100);
  b.mowi(true);
  z.mija(OGON_DRUGIEJ_MS * 4);
  sprawdz("stary ogon nie otwiera wejść w trakcie nowej mowy", !b.stan().wlasny && !b.stan().drugi);
  b.mowi(false); z.mija(OGON_DRUGIEJ_MS);
  sprawdz("po nowej mowie i ogonie otwarte", b.stan().wlasny && b.stan().drugi);
}

// 4. Ręczne wyciszenie człowieka nie jest otwierane przez bramkę.
{
  const { z, b } = nowa();
  b.recznie(true);
  sprawdz("wyciszony ręcznie: własny zamknięty, głos drugiej osoby otwarty", !b.stan().wlasny && b.stan().drugi);
  b.mowi(true); b.mowi(false); z.mija(OGON_DRUGIEJ_MS * 2);
  sprawdz("po mowie przewodnika wyciszenie ręczne zostaje", !b.stan().wlasny && b.stan().drugi);
  b.recznie(false);
  sprawdz("odciszenie ręczne otwiera własny mikrofon", b.stan().wlasny);
}

// 5. Koniec rozmowy zdejmuje wszystko: ogony, mowę i ręczne wyciszenie.
{
  const { z, b } = nowa();
  b.recznie(true); b.mowi(true); b.mowi(false);
  b.reset();
  sprawdz("po resecie wszystko otwarte", b.stan().wlasny && b.stan().drugi && !b.stan().mowi);
  sprawdz("po resecie nie zostaje żaden zegar", z.oczekujacych() === 0);
}

// 6. Błąd odbiorcy nie psuje bramki.
{
  const z = zegar(), b = utworzBramke({ czasomierz: z, naZmiane: () => { throw new Error("odbiorca padł"); } });
  b.mowi(true);
  sprawdz("bramka działa mimo błędu odbiorcy", !b.stan().wlasny);
}

if (bledy) { console.log("Błędów: " + bledy); process.exit(1); }
console.log("bramka echa: wszystkie próby przeszły");
