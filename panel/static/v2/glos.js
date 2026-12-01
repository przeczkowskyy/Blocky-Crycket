// Głos w pokoju Sesja (D-220): agent mówi (synteza mowy przeglądarki) i słucha (rozpoznawanie mowy przeglądarki, pl-PL).
// Prywatność: rozpoznawanie mowy w Chrome i Edge wysyła dźwięk do usługi producenta przeglądarki, dlatego włącza je
// świadomie człowiek (przycisk „Agent prowadzi”), a ekran mówi o tym wprost. Nic z tego nie przechodzi przez serwer panelu.
const okno = typeof window !== "undefined" ? window : {};
const Rozpoznawanie = okno.SpeechRecognition || okno.webkitSpeechRecognition || null;

export const maSluch = () => !!Rozpoznawanie;
export const maMowe = () => !!okno.speechSynthesis && typeof okno.SpeechSynthesisUtterance === "function";

let glosPL = null;
function wybierzGlos() {
  const glosy = okno.speechSynthesis.getVoices().filter((g) => /^pl/i.test(g.lang));
  glosPL = glosy.find((g) => /natural|online/i.test(g.name)) || glosy.find((g) => g.localService === false) || glosy[0] || null;
}
if (maMowe()) {
  wybierzGlos();
  okno.speechSynthesis.addEventListener("voiceschanged", wybierzGlos);
}

let mowiDo = 0;                                                // do kiedy agent mówi (ms) — wtedy nie słuchamy własnego głosu
export function czyMowi() { return Date.now() < mowiDo; }
/** Dzieli wypowiedź na zdania — tak samo dla mówienia i dla pobierania głosu z wyprzedzeniem. */
export function podzielNaZdania(tekst) {
  return (String(tekst || "").match(/[^.!?…]+(?:[.!?…]+["”]?|$)/g) || []).map((z) => z.trim()).filter(Boolean);
}
let seria = 0;                                                 // każde nowe mow() i ucisz() przerywa poprzednią serię zdań
let silnik = null;                                             // własny sposób powiedzenia zdania: (tekst) => Promise<boolean>; null = synteza przeglądarki
let dzwiek = null;                                             // odtwarzany właśnie plik z serwera
/** Podmienia sposób mówienia (np. głos z serwera panelu). `null` wraca do syntezy mowy przeglądarki. */
export function ustawSilnikMowy(fn) { silnik = typeof fn === "function" ? fn : null; }
/** Odtwarza gotowy dźwięk (Blob). Obietnica: true po odtworzeniu do końca, false przy błędzie albo przerwaniu. */
export function odtworz(blob) {
  return new Promise((gotowe) => {
    const adres = URL.createObjectURL(blob), a = new Audio(adres);
    let zamkniete = false;
    const koniec = (ok) => {
      if (zamkniete) return;
      zamkniete = true;
      URL.revokeObjectURL(adres);
      if (dzwiek === a) dzwiek = null;
      mowiDo = Date.now() + 500;
      gotowe(ok);
    };
    a.onended = () => koniec(true);
    a.onerror = () => koniec(false);
    a.onpause = () => { if (!a.ended) koniec(false); };
    dzwiek = a;
    mowiDo = Date.now() + 60000;
    a.play().catch(() => koniec(false));
  });
}
export function ucisz() {
  seria += 1;
  if (maMowe()) okno.speechSynthesis.cancel();
  if (dzwiek) { try { dzwiek.pause(); } catch (e) { /* nic */ } }
  mowiDo = 0;
  oglos(false);
}
/** Jedna wypowiedź; obietnica kończy się, gdy skończy (true) albo gdy mowy nie ma lub się nie udała (false). */
function mowJedno(tekst) {
  return new Promise((gotowe) => {
    if (!maMowe() || !tekst) return gotowe(false);
    okno.speechSynthesis.cancel();
    const w = new okno.SpeechSynthesisUtterance(String(tekst));
    w.lang = "pl-PL";
    if (glosPL) w.voice = glosPL;
    w.rate = 1.04;
    mowiDo = Date.now() + 60000;
    let zamkniete = false;
    const koniec = (ok) => {
      if (zamkniete) return;
      zamkniete = true;
      clearTimeout(bezpiecznik);
      mowiDo = Date.now() + 500;
      gotowe(ok);
    };
    // bezpiecznik: część przeglądarek bez zainstalowanego głosu nie zgłasza końca wypowiedzi
    const bezpiecznik = setTimeout(() => koniec(false), 2500 + String(tekst).length * 95);
    w.onend = () => koniec(true);
    w.onerror = () => koniec(false);
    okno.speechSynthesis.speak(w);
  });
}
/**
 * Mówi po polsku zdanie po zdaniu (długie wypowiedzi przeglądarka potrafi uciąć). Nowe mow() albo ucisz() przerywa
 * poprzednie. Obietnica: true, gdy powiedziane do końca; false, gdy przerwane albo mowy nie ma.
 */
let naMowienie = null;                                         // (czyMowi) => void — np. kot-agent rusza ustami
export function sluchajMowienia(fn) { naMowienie = typeof fn === "function" ? fn : null; }
function oglos(czy) { if (naMowienie) { try { naMowienie(czy); } catch (e) { /* nic */ } } }
export async function mow(tekst) {
  const moja = ++seria;
  if (!silnik && !maMowe()) return false;
  oglos(true);
  if (dzwiek) { try { dzwiek.pause(); } catch (e) { /* nic */ } }
  const zdania = podzielNaZdania(tekst);
  for (const z of zdania) {
    if (moja !== seria) return false;
    await (silnik ? silnik(z) : mowJedno(z));
  }
  if (moja === seria) oglos(false);
  return moja === seria;
}

/** Ciągłe słuchanie mikrofonu tej osoby. naTekst({tekst, koncowy}); naStan("slucha" | "brak_zgody" | "stop"). */
export class Sluch {
  constructor(naTekst, naStan) {
    this.naTekst = naTekst;
    this.naStan = naStan || (() => {});
    this.wlaczony = false;
    this.r = null;
  }
  start() {
    if (!Rozpoznawanie) return false;
    if (this.wlaczony) return true;
    this.wlaczony = true;
    this.odmowa = false;
    this._nowe();
    return true;
  }
  _nowe() {
    const r = new Rozpoznawanie();
    r.lang = "pl-PL";
    r.continuous = true;
    r.interimResults = true;
    r.maxAlternatives = 1;
    r.onresult = (ev) => {
      if (czyMowi()) return;
      for (let i = ev.resultIndex; i < ev.results.length; i++) {
        const w = ev.results[i];
        const tekst = String(w[0].transcript || "").trim();
        if (tekst) this.naTekst({ tekst: tekst, koncowy: !!w.isFinal });
      }
    };
    r.onerror = (ev) => {
      if (ev.error === "not-allowed" || ev.error === "service-not-allowed") { this.wlaczony = false; this.odmowa = true; this.naStan("brak_zgody"); }
    };
    r.onend = () => {                                          // przeglądarka sama kończy po ciszy — wznawiamy
      if (!this.wlaczony) { if (!this.odmowa) this.naStan("stop"); return; }
      setTimeout(() => { if (this.wlaczony) { try { this._nowe(); } catch (e) { /* nic */ } } }, 250);
    };
    this.r = r;
    try { r.start(); this.naStan("slucha"); } catch (e) { /* już działa */ }
  }
  stop() {
    this.wlaczony = false;
    if (this.r) { try { this.r.stop(); } catch (e) { /* nic */ } }
  }
}

// ---------------------------------------------------------------- komendy głosowe
const L = "a-ząćęłńóśźż";
const slowo = (wz) => new RegExp("(?:^|[^" + L + "])(?:" + wz + ")(?=$|[^" + L + "])", "i");
const ODPOWIEDZ = new RegExp("(?:^|[^" + L + "])(?:zapisz\\s+)?odpowied[źz]\\s*[:,–-]?\\s+(.{3,})$", "i");
const POKOJ_WZ = new RegExp("(?:^|[^" + L + "])(?:poka[żz]|otw[óo]rz|przejd[źz]\\s+do|id[źz]\\s+do|wr[óo][ćc]\\s+do)\\s+(?:pok[óo]ju?\\s+)?" +
  "(dzi[śs]|dzisiaj|sesj[ęeai]|wytw[óo]rni[ęeai]|planu?(?:\\s+gry)?|harmonogramu?|marketingu?)(?=$|[^" + L + "])", "i");
const CALOSC_WZ = slowo("ca[łl]y\\s+panel|poka[żz]\\s+ca[łl]o[śs][ćc]|wr[óo][ćc]\\s+do\\s+ca[łl]o[śs]ci|poka[żz]\\s+plansz[ęe]");
function idPokoju(slowoPokoju) {
  const s = slowoPokoju.toLowerCase();
  return s.startsWith("dzi") ? "dzis" : s.startsWith("sesj") ? "sesja" : s.startsWith("wytw") ? "wytwornia" : s.startsWith("marketing") ? "marketing" : "plan";
}
const WZORCE = [
  ["cofnij", slowo("cofnij|anuluj|nie\\s+zapisuj")],
  ["akceptuj", slowo("akceptuj[eę]|akceptujemy|zaakceptuj[" + L + "]*|zatwierdzam[" + L + "]*")],
  ["popraw", slowo("do\\s+poprawy|do\\s+poprawki")],
  ["dalej", slowo("nast[ęe]pn[aey]|dalej|pomi[ńn]")],
  ["wstecz", slowo("poprzedni[ae]?|wr[óo][ćc]")],
  ["zdanie", slowo("co\\s+o\\s+tym\\s+my[śs]lisz")],
  ["stop", slowo("zatrzymaj\\s+agenta|koniec\\s+sesji")],
];
/**
 * Komenda z wypowiedzi: {typ, reszta?} albo null. Żeby zwykła rozmowa nie zapisywała decyzji, komenda działa tylko
 * w krótkiej wypowiedzi (do 5 słów) albo po zwrocie „agent, …”. Wyjątek: „odpowiedź: …” — reszta zdania to treść odpowiedzi.
 */
export function rozpoznajKomende(tekst) {
  const t = String(tekst || "").trim().replace(/[.!?…]+$/, "");
  if (!t) return null;
  const doAgenta = /^(agent|agencie)(?=$|[^a-ząćęłńóśźż])[,\s]*/i;
  const zwrot = doAgenta.test(t);
  const czysty = t.replace(doAgenta, "");
  const odp = ODPOWIEDZ.exec(czysty);
  if (odp) return { typ: "odpowiedz", reszta: odp[1].trim() };
  const popr = /^do\s+popraw(?:y|ki)\s*[:,–-]?\s+(.{3,})$/i.exec(czysty);   // „do poprawy: co poprawić” — reszta to komentarz
  if (popr) return { typ: "popraw", reszta: popr[1].trim() };
  const krotka = czysty.split(/\s+/).filter(Boolean).length <= 5;
  const pok = POKOJ_WZ.exec(czysty);                           // „pokaż plan”, „przejdź do marketingu”, „wróć do sesji”
  if (pok && (krotka || zwrot)) return { typ: "pokoj", reszta: idPokoju(pok[1]) };
  if (CALOSC_WZ.test(czysty) && (krotka || zwrot)) return { typ: "calosc" };
  for (const [typ, wz] of WZORCE) {
    if (wz.test(czysty) && (krotka || zwrot)) return { typ: typ };
  }
  return null;
}
