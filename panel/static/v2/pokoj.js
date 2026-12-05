// Wspólny pokój (D-225): Karol i Paweł w jednej rozmowie głosowej z przewodnikiem, bez zewnętrznego komunikatora.
// Serwer w chmurze trzyma tylko to, kto jest w panelu i w rozmowie, wspólną scenę i krótkie wiadomości zestawiające
// połączenie; sam głos idzie bezpośrednio między przeglądarkami (WebRTC). Działa tak samo z adresu w chmurze
// (ciasteczko) i z panelu na komputerze (żeton w nagłówku — adres i żeton podaje serwer panelu).
// Każda strona wysyła jedną ścieżkę dźwięku ze swojego „miksera”: własny mikrofon, a u osoby, u której działa
// przewodnik — także jego głos. Dzięki temu druga osoba słyszy przewodnika bez osobnej rozmowy z usługą.
import { obserwujBramke, ustawieniaMikrofonu as ustawieniaMikrofonuPrzewodnika } from "./przewodnik.js";

const SERWERY = [{ urls: "stun:stun.cloudflare.com:3478" }, { urls: "stun:stun.l.google.com:19302" }];
const OKRES_SPOKOJNY = 7000, OKRES_W_ROZMOWIE = 2000, OKRES_ZESTAWIANIA = 700;

let ust = null;                                                // { baza, zeton, ja, naStan, naScene, naGlos }
let osoby = [], scenaWersja = null, poSygnale = 0, zegar = 0, szybkoDo = 0;
let wRozmowie = false, prowadze = false, wyciszony = false;
let mikser = null, wyjscie = null, mikrofon = null, pc = null, robieOferte = false, ignoruje = false;
let zdalny = null, glosnik = null, miernik = null, probki = null;
// Gdy u tej osoby mówi przewodnik, jego głos może wrócić przez mikrofon (własny albo drugiej osoby) i zabrzmieć jak pogłos.
// Dlatego w tym czasie własny mikrofon idzie do drugiej osoby ciszej, a jej głos z głośnika jest przyciszony (bramka echa, bramka.js).
const GLOSNOSC_WYSYLKI_PRZY_PRZEWODNIKU = 0.25, GLOSNOSC_ODBIORU_PRZY_PRZEWODNIKU = 0.2;
let bramkaMikrofonu = null, przewodnikMowi = false, obserwujeBramke = false;
function ustawGlosnosci() {
  try { if (bramkaMikrofonu && mikser) bramkaMikrofonu.gain.setTargetAtTime(przewodnikMowi ? GLOSNOSC_WYSYLKI_PRZY_PRZEWODNIKU : 1, mikser.currentTime, 0.02); } catch (err) { /* nic */ }
  try { if (glosnik) glosnik.volume = przewodnikMowi ? GLOSNOSC_ODBIORU_PRZY_PRZEWODNIKU : 1; } catch (err) { /* nic */ }
}

export const dostepny = () => !!ust;
export const jestem = () => (ust ? ust.ja : "");
export const wPokoju = () => wRozmowie;
export const czyWyciszony = () => wyciszony;
/** Osoby w panelu (bez wywołującego): [{ kto, w_panelu, w_rozmowie, prowadzi }]. */
export const inni = () => osoby.filter((o) => ust && o.kto !== ust.ja);
/** Druga osoba, która jest teraz w rozmowie (albo null). */
export const rozmowca = () => inni().find((o) => o.w_rozmowie) || null;
export const polaczony = () => !!(pc && pc.connectionState === "connected");
/** Strumień głosu drugiej osoby (gdy połączona) — przewodnik dostaje go jako drugie wejście. */
export const glosDrugiejOsoby = () => (polaczony() ? zdalny : null);
/** Głośność drugiej osoby 0–1 (do animacji kuli u osoby, która tylko słucha przewodnika). */
export function poziomZdalny() {
  if (!miernik) return 0;
  miernik.getByteTimeDomainData(probki);
  let szczyt = 0;
  for (let i = 0; i < probki.length; i += 4) szczyt = Math.max(szczyt, Math.abs(probki[i] - 128));
  return Math.min(1, szczyt / 60);
}

async function wyslij(sciezka, dane) {
  const naglowki = { "Content-Type": "application/json" };
  if (ust.zeton) naglowki["X-BC-Wejscie"] = ust.zeton;
  const r = await fetch(ust.baza + sciezka, { method: "POST", cache: "no-store", credentials: ust.baza ? "omit" : "same-origin", headers: naglowki, body: JSON.stringify(dane || {}) });
  if (!r.ok) throw new Error("Pokój odpowiedział błędem " + r.status);
  return r.json();
}
function oglos() { try { if (ust && ust.naStan) ust.naStan(); } catch (err) { /* ekran */ } }
function sygnal(dane) {
  const do_ = rozmowca();
  if (do_) wyslij("/api/pokoj/sygnal", { do: do_.kto, dane: dane }).catch(() => {});
  szybkoDo = Date.now() + 15000;
}

function zamknijPolaczenie() {
  if (pc) { try { pc.close(); } catch (err) { /* nic */ } }
  pc = null;
  zdalny = null;
  miernik = null;
  if (glosnik) glosnik.srcObject = null;
  if (ust && ust.naGlos) ust.naGlos(null);
}
function otworzPolaczenie() {
  pc = new RTCPeerConnection({ iceServers: SERWERY });
  wyjscie.stream.getTracks().forEach((t) => pc.addTrack(t, wyjscie.stream));
  pc.onicecandidate = (ev) => { if (ev.candidate) sygnal({ lod: ev.candidate }); };
  pc.onnegotiationneeded = async () => {
    try { robieOferte = true; await pc.setLocalDescription(); sygnal({ opis: pc.localDescription }); } catch (err) { /* ponowi się */ } finally { robieOferte = false; }
  };
  pc.ontrack = (ev) => {
    zdalny = ev.streams[0] || new MediaStream([ev.track]);
    if (!glosnik) { glosnik = new Audio(); glosnik.autoplay = true; }
    glosnik.srcObject = zdalny;
    ustawGlosnosci();
    glosnik.play().catch(() => {});
    try { miernik = mikser.createAnalyser(); miernik.fftSize = 256; probki = new Uint8Array(miernik.fftSize); mikser.createMediaStreamSource(zdalny).connect(miernik); } catch (err) { miernik = null; }
  };
  pc.onconnectionstatechange = () => {
    if (!pc) return;
    if (pc.connectionState === "connected" && ust.naGlos) ust.naGlos(zdalny);
    if (pc.connectionState === "failed") zamknijPolaczenie();
    oglos();
  };
}
async function naSygnal(s) {
  const d = s.dane || {};
  if (!wRozmowie) return;
  if (!pc) otworzPolaczenie();
  try {
    if (d.opis) {
      const kolizja = d.opis.type === "offer" && (robieOferte || pc.signalingState !== "stable");
      ignoruje = ust.ja === "Karol" && kolizja;               // przy jednoczesnych ofertach ustępuje Paweł
      if (ignoruje) return;
      await pc.setRemoteDescription(d.opis);
      if (d.opis.type === "offer") { await pc.setLocalDescription(); sygnal({ opis: pc.localDescription }); }
    } else if (d.lod) {
      try { await pc.addIceCandidate(d.lod); } catch (err) { if (!ignoruje) throw err; }
    }
  } catch (err) { /* zła kolejność wiadomości — następna oferta to naprawi */ }
}

async function puls() {
  if (!ust) return;
  let d;
  try { d = await wyslij("/api/pokoj/puls", { w_rozmowie: wRozmowie, prowadzi: prowadze, po: poSygnale }); } catch (err) { return; }
  const bylo = JSON.stringify(osoby);
  osoby = d.osoby || [];
  for (const s of d.sygnaly || []) { poSygnale = Math.max(poSygnale, s.nr); await naSygnal(s); }
  const drugi = rozmowca();
  if (wRozmowie && drugi && !pc) { otworzPolaczenie(); szybkoDo = Date.now() + 15000; }
  if (pc && !drugi) zamknijPolaczenie();
  const wersja = d.scena ? d.scena.wersja : 0;                  // pierwszy odczyt tylko zapamiętuje stan; potem każda zmiana od drugiej osoby przestawia ekran
  if (scenaWersja === null) scenaWersja = wersja;
  else if (wersja !== scenaWersja) {
    scenaWersja = wersja;
    if (wRozmowie && d.scena.kto !== ust.ja && ust.naScene) ust.naScene(d.scena);
  }
  if (bylo !== JSON.stringify(osoby)) oglos();
}
function petla() {
  clearTimeout(zegar);
  const okres = Date.now() < szybkoDo ? OKRES_ZESTAWIANIA : wRozmowie || rozmowca() ? OKRES_W_ROZMOWIE : OKRES_SPOKOJNY;
  zegar = setTimeout(async () => { if (!document.hidden || wRozmowie) await puls(); petla(); }, okres);
}

/** Włącza pokój: o = { baza: "" albo adres chmury, zeton, ja, naStan(), naScene(scena), naGlos(strumień albo null) }. */
export function ustaw(o) {
  ust = o;
  if (!obserwujeBramke) { obserwujeBramke = true; obserwujBramke((s) => { przewodnikMowi = !s.drugi; ustawGlosnosci(); }); }
  puls().then(petla);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) puls(); });
}
/** Dołącza do rozmowy: mikrofon, mikser i ogłoszenie obecności. Rzuca, gdy nie ma zgody na mikrofon. */
export async function dolacz() {
  if (!ust || wRozmowie) return;
  mikrofon = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, voiceIsolation: true, channelCount: 1 } });
  mikser = new (window.AudioContext || window.webkitAudioContext)();
  wyjscie = mikser.createMediaStreamDestination();
  bramkaMikrofonu = mikser.createGain();                         // tędy własny mikrofon idzie do drugiej osoby; ściszany, gdy mówi przewodnik
  mikser.createMediaStreamSource(mikrofon).connect(bramkaMikrofonu);
  bramkaMikrofonu.connect(wyjscie);
  ustawGlosnosci();
  await mikser.resume().catch(() => {});
  wRozmowie = true;
  wyciszony = false;
  szybkoDo = Date.now() + 15000;
  await puls();
  petla();
  oglos();
}
export function rozlacz() {
  if (!wRozmowie) return;
  wRozmowie = false;
  prowadze = false;
  zamknijPolaczenie();
  if (mikrofon) mikrofon.getTracks().forEach((t) => t.stop());
  if (mikser) mikser.close().catch(() => {});
  mikrofon = mikser = wyjscie = bramkaMikrofonu = null;
  puls().then(petla);
  oglos();
}
export function wycisz(czy) {
  wyciszony = !!czy;
  if (mikrofon) mikrofon.getAudioTracks().forEach((t) => { t.enabled = !wyciszony; });
  oglos();
}
/** Ogłasza, że u tej osoby działa przewodnik (druga osoba wtedy tylko dołącza, nie zaczyna własnej rozmowy z usługą). */
export function ustawProwadzenie(czy) { prowadze = !!czy && wRozmowie; puls(); }
/** Dokłada strumień (głos przewodnika) do tego, co słyszy druga osoba; zwraca funkcję, która go odłącza. */
export function dolozDoWysylki(strumien) {
  if (!mikser || !wyjscie || !strumien) return () => {};
  const zrodlo = mikser.createMediaStreamSource(strumien);
  zrodlo.connect(wyjscie);
  return () => { try { zrodlo.disconnect(); } catch (err) { /* nic */ } };
}
/** Do diagnozy w konsoli (`bcPokoj.diagnozaDzwieku()`): co przeglądarka naprawdę włączyła w mikrofonach i czy bramka echa ściszyła dźwięk. */
export function diagnozaDzwieku() {
  let pokoj = null;
  try { const t = mikrofon && mikrofon.getAudioTracks()[0], u = t && t.getSettings(); if (u) pokoj = { echoCancellation: u.echoCancellation, noiseSuppression: u.noiseSuppression, autoGainControl: u.autoGainControl, wlaczony: t.enabled }; } catch (err) { /* nic */ }
  return { mikrofonPokoju: pokoj, mikrofonPrzewodnika: ustawieniaMikrofonuPrzewodnika(), przewodnikMowi: przewodnikMowi,
    glosnoscOdbioru: glosnik ? glosnik.volume : null, glosnoscWysylki: bramkaMikrofonu ? bramkaMikrofonu.gain.value : null };
}
/** Pokazuje drugiej osobie tę samą sprawę albo pokój. */
export function pokazInnym(zmiana) {
  if (!ust || !wRozmowie) return;
  const d = {};
  if (typeof zmiana.sprawa === "string" && zmiana.sprawa) d.sprawa = zmiana.sprawa;
  if (typeof zmiana.pokoj === "string") d.pokoj = zmiana.pokoj || "calosc";
  if (d.sprawa || d.pokoj) wyslij("/api/pokoj/scena", d).catch(() => {});
}
window.addEventListener("pagehide", () => { if (wRozmowie) { wRozmowie = false; try { wyslij("/api/pokoj/puls", { w_rozmowie: false, prowadzi: false, po: poSygnale }); } catch (err) { /* nic */ } } });
