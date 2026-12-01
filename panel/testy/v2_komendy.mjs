// Komendy głosowe nowego ekranu (static/v2/glos.js: rozpoznajKomende) — które wypowiedzi mogą coś zapisać, a które nie.
// Uruchamiane przez testy/test_v2_komendy.py:  node testy/v2_komendy.mjs <ścieżka do glos.js>
import { pathToFileURL } from "node:url";
const { rozpoznajKomende: r } = await import(pathToFileURL(process.argv[2]).href);

// [wypowiedź, oczekiwany typ komendy albo null]
const proby = [
  // krótkie komendy
  ["Akceptujemy.", "akceptuj"], ["akceptuję", "akceptuj"], ["no dobra akceptujemy", "akceptuj"], ["zatwierdzam", "akceptuj"],
  ["do poprawy", "popraw"], ["następne", "dalej"], ["Dalej", "dalej"], ["pomiń", "dalej"], ["wróć", "wstecz"], ["poprzednia", "wstecz"],
  ["cofnij", "cofnij"], ["nie zapisuj", "cofnij"], ["co o tym myślisz", "zdanie"], ["koniec sesji", "stop"], ["zatrzymaj agenta", "stop"],
  // treść po komendzie
  ["odpowiedź: zostaje wariant pierwszy z trzema tierami", "odpowiedz"], ["zapisz odpowiedź kuźnię prowadzi Paweł", "odpowiedz"],
  ["do poprawy: za ciemne niebo i brak konturu chmur przy samym horyzoncie", "popraw"],
  // przełączanie pokojów
  ["pokaż plan", "pokoj"], ["Pokaż harmonogram.", "pokoj"], ["przejdź do marketingu", "pokoj"], ["wróć do sesji", "pokoj"],
  ["otwórz wytwórnię", "pokoj"], ["pokaż dziś", "pokoj"], ["cały panel", "calosc"], ["pokaż całość", "calosc"],
  ["pokaż mi proszę ten plan który wczoraj ustaliliśmy razem z Pawłem", null],
  // zwrot do agenta pozwala na dłuższe zdanie
  ["agent, zastanowiliśmy się i to akceptujemy bez żadnych zmian", "akceptuj"],
  // zwykła rozmowa NIE może niczego zapisać
  ["zastanawiam się czy my to w ogóle akceptujemy w takiej formie", null],
  ["to jest dalekie od ideału ale poprawimy później jakoś", null],
  ["myślę że to jest do poprawy ale dopiero po premierze gry", null],
  ["podaj dalej tę informację Pawłowi bo on jeszcze nic nie wie", null],
  ["nieakceptujemy", null], ["agentka", null], ["", null], ["   ", null],
];
let zle = 0;
for (const [t, ocz] of proby) {
  const w = r(t), typ = w ? w.typ : null;
  if (typ !== ocz) { zle += 1; console.log("BŁĄD:", JSON.stringify(t), "→", typ, "(oczekiwano", ocz + ")"); }
}
const tresci = [
  [r("odpowiedź: zostaje wariant pierwszy").reszta, "zostaje wariant pierwszy"],
  [r("do poprawy: za ciemne niebo").reszta, "za ciemne niebo"],
  [(r("do poprawy") || {}).reszta, undefined],
  [r("pokaż harmonogram").reszta, "plan"], [r("przejdź do marketingu").reszta, "marketing"], [r("wróć do sesji").reszta, "sesja"],
  [r("otwórz wytwórnię").reszta, "wytwornia"], [r("pokaż dziś").reszta, "dzis"], [r("agent, pokaż plan gry").reszta, "plan"],
  [r("agent, pokaż nam teraz proszę plan gry"), null],          // czasownik i pokój muszą stać obok siebie
];
for (const [jest, ma] of tresci) {
  if (jest !== ma) { zle += 1; console.log("BŁĄD treści:", JSON.stringify(jest), "(oczekiwano", JSON.stringify(ma) + ")"); }
}
console.log("komendy głosowe:", proby.length + tresci.length - zle, "z", proby.length + tresci.length);
process.exit(zle ? 1 : 0);
