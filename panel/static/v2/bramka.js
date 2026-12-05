// Bramka echa przewodnika (5.12.2026). Gdy przewodnik mówi — i jeszcze chwilę po tym — wejścia, którymi jego własny głos
// mógłby wrócić do niego (własny mikrofon, głos drugiej osoby ze wspólnego pokoju), są zamknięte. Serwer i tak nie pozwala
// przerywać przewodnikowi (zdarzenie „interruption” jest wyłączone w agent.json), więc zamknięcie niczego nie odbiera:
// to, co ktoś powie w trakcie, usługa odrzuciłaby, a echo przestaje się liczyć jako wypowiedź człowieka.
// Czysty automat bez przeglądarki — próbowany w Node (testy/bramka.mjs).
export const OGON_WLASNEGO_MS = 250;      // własny mikrofon: echo z głośnika wraca niemal od razu
export const OGON_DRUGIEJ_MS = 500;       // druga osoba: głos wraca przez sieć, jej głośnik i mikrofon, zwykle 300–500 ms po głosie

/**
 * o.naZmiane(stan) — wołane przy każdej zmianie; stan = { wlasny, drugi, mowi }:
 *   wlasny — czy własny mikrofon trafia do przewodnika, drugi — czy do niego trafia głos drugiej osoby, mowi — czy przewodnik mówi.
 * o.czasomierz — { ustaw(fn, ms), zdejmij(id) } (do prób); domyślnie setTimeout/clearTimeout.
 */
export function utworzBramke(o) {
  const cz = o.czasomierz || { ustaw: (f, ms) => setTimeout(f, ms), zdejmij: (id) => clearTimeout(id) };
  let mowi = false, ogonWlasny = false, ogonDrugi = false, recznie = false, zegarWlasny = 0, zegarDrugi = 0, ostatni = "";
  const stan = () => ({ wlasny: !(recznie || mowi || ogonWlasny), drugi: !(mowi || ogonDrugi), mowi: mowi });
  function oglos() {
    const s = stan(), klucz = JSON.stringify(s);
    if (klucz === ostatni) return;
    ostatni = klucz;
    try { if (o.naZmiane) o.naZmiane(s); } catch (err) { /* odbiorca nie może zepsuć bramki */ }
  }
  function zdejmij() { if (zegarWlasny) cz.zdejmij(zegarWlasny); if (zegarDrugi) cz.zdejmij(zegarDrugi); zegarWlasny = zegarDrugi = 0; }
  return {
    stan: stan,
    /** Przewodnik zaczął (czy = true) albo skończył mówić; po końcu wejścia otwierają się z opóźnieniem (ogon). */
    mowi(czy) {
      zdejmij();
      if (czy) { mowi = ogonWlasny = ogonDrugi = true; }
      else {
        mowi = false;
        zegarWlasny = cz.ustaw(() => { zegarWlasny = 0; ogonWlasny = false; oglos(); }, o.ogonWlasnyMs == null ? OGON_WLASNEGO_MS : o.ogonWlasnyMs);
        zegarDrugi = cz.ustaw(() => { zegarDrugi = 0; ogonDrugi = false; oglos(); }, o.ogonDrugiMs == null ? OGON_DRUGIEJ_MS : o.ogonDrugiMs);
      }
      oglos();
    },
    /** Ręczne wyciszenie własnego mikrofonu przez człowieka — bramka go nie otworzy. */
    recznie(czy) { recznie = !!czy; oglos(); },
    /** Koniec rozmowy: wszystko otwarte, bez ogonów i bez ręcznego wyciszenia. */
    reset() { zdejmij(); mowi = ogonWlasny = ogonDrugi = recznie = false; oglos(); },
  };
}
