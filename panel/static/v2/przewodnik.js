// Przewodnik głosowy (ElevenLabs Agents, D-223): rozmowa idzie wprost z przeglądarki do ElevenLabs, a agent steruje
// ekranem przez narzędzia wykonywane tutaj, w przeglądarce. Klucz usługi zostaje na serwerze panelu — ekran dostaje
// tylko jednorazowy adres rozmowy. Biblioteka ElevenLabs leży lokalnie w v2/elevenlabs/ (zabezpieczenia panelu nie
// wpuszczają skryptów z internetu) i wczytuje się dopiero przy pierwszej rozmowie.
import { utworzBramke } from "./bramka.js";

let rozmowa = null, wczytywanie = null, tryb = "wyl";          // wyl | laczy | slucha | mowi

// Bramka echa: gdy przewodnik mówi (i chwilę po tym), jego własny mikrofon i głos drugiej osoby ze wspólnego pokoju nie trafiają do
// niego — inaczej słyszy sam siebie (z głośnika albo przez mikrofon drugiej osoby), bierze to za człowieka i sam sobie przerywa.
const bramyDrugiej = new Set(), obserwatorzy = new Set();
const bramka = utworzBramke({ naZmiane: zastosujBramke });
function zastosujBramke(s) {
  try {
    const w = wejscie();
    if (w && w.inputStream) w.inputStream.getAudioTracks().forEach((t) => { t.enabled = s.wlasny; });
    else if (rozmowa) rozmowa.setMicMuted(!s.wlasny);
  } catch (err) { /* nic */ }
  bramyDrugiej.forEach((b) => { try { b.gain.setTargetAtTime(s.drugi ? 1 : 0, b.context.currentTime, 0.015); } catch (err) { /* nic */ } });
  obserwatorzy.forEach((f) => { try { f(s); } catch (err) { /* nic */ } });
}
/** Wołane przy każdej zmianie bramki ({ wlasny, drugi, mowi }) i od razu z bieżącym stanem; zwraca funkcję odłączającą. */
export function obserwujBramke(f) { obserwatorzy.add(f); try { f(bramka.stan()); } catch (err) { /* nic */ } return () => obserwatorzy.delete(f); }

function biblioteka() {
  if (window.ElevenLabsClient) return Promise.resolve(window.ElevenLabsClient);
  if (!wczytywanie) {
    wczytywanie = new Promise((ok, zle) => {
      const s = document.createElement("script");
      s.src = new URL("v2/elevenlabs/lib.iife.js", document.baseURI).href;
      s.onload = () => (window.ElevenLabsClient ? ok(window.ElevenLabsClient) : zle(new Error("Biblioteka rozmowy nie wczytała się poprawnie.")));
      s.onerror = () => { wczytywanie = null; zle(new Error("Nie udało się wczytać biblioteki rozmowy.")); };
      document.head.appendChild(s);
    });
  }
  return wczytywanie;
}

export const aktywny = () => !!rozmowa || tryb === "laczy";
export const trybRozmowy = () => tryb;

/** Głośność 0–1: gdy agent mówi — jego głos, gdy słucha — mikrofon. Do animacji kuli. */
export function poziom() {
  if (!rozmowa) return 0;
  try { return Math.min(1, (tryb === "mowi" ? rozmowa.getOutputVolume() : rozmowa.getInputVolume()) * 1.6) || 0; } catch (err) { return 0; }
}

/**
 * Zaczyna rozmowę. o.adres — jednorazowy adres z serwera panelu; o.zmienne — imię i powitanie; o.narzedzia — funkcje,
 * którymi agent steruje ekranem (zwracają tekst dla agenta); o.naTryb(tryb), o.naWypowiedz({kto, tekst}), o.naKoniec(powód).
 */
export async function start(o) {
  if (aktywny()) return;
  tryb = "laczy";
  o.naTryb && o.naTryb(tryb);
  const koniec = (powod) => {
    const byla = rozmowa || tryb !== "wyl";
    rozmowa = null;
    tryb = "wyl";
    bramka.reset();
    if (byla) { o.naTryb && o.naTryb(tryb); o.naKoniec && o.naKoniec(powod || ""); }
  };
  try {
    const E = await biblioteka();
    const baza = new URL("v2/elevenlabs/", document.baseURI).href;
    const narzedzia = {};
    Object.keys(o.narzedzia || {}).forEach((nazwa) => {
      narzedzia[nazwa] = async (parametry) => {
        try { return String(await o.narzedzia[nazwa](parametry || {})); }
        catch (err) { return "Błąd narzędzia: " + (err && err.message ? err.message : "nie udało się"); }
      };
    });
    rozmowa = await E.Conversation.startSession({
      signedUrl: o.adres,
      connectionType: "websocket",
      dynamicVariables: o.zmienne || {},
      clientTools: narzedzia,
      workletPaths: { rawAudioProcessor: baza + "rawAudioProcessor.js", audioConcatProcessor: baza + "audioConcatProcessor.js" },
      onModeChange: (m) => { if (!rozmowa && tryb === "wyl") return; tryb = m && m.mode === "speaking" ? "mowi" : "slucha"; bramka.mowi(tryb === "mowi"); o.naTryb && o.naTryb(tryb); },
      onMessage: (w) => { if (w && w.message) o.naWypowiedz && o.naWypowiedz({ kto: (w.role || w.source) === "user" ? "ty" : "agent", tekst: String(w.message) }); },
      onUnhandledClientToolCall: (w) => { o.naWypowiedz && o.naWypowiedz({ kto: "system", tekst: "Agent chciał użyć nieznanego narzędzia: " + ((w && w.tool_name) || "?") }); },
      onError: (komunikat) => { o.naBlad && o.naBlad(String(komunikat || "błąd rozmowy")); },
      onDisconnect: (d) => koniec(d && d.reason === "error" ? d.message || "błąd połączenia" : ""),
    });
    zastosujBramke(bramka.stan());                               // powitanie mogło zacząć się, zanim rozmowa była gotowa
    if (tryb === "laczy") { tryb = "slucha"; o.naTryb && o.naTryb(tryb); }
  } catch (err) {
    koniec("");
    throw new Error(/NotAllowed|Permission|denied/i.test(String(err && (err.name + err.message))) ? "Brak zgody na mikrofon — bez niego przewodnik Cię nie usłyszy." : (err && err.message) || "Nie udało się zacząć rozmowy.");
  }
}

export async function stop() {
  const r = rozmowa;
  if (!r) return;
  try { await r.endSession(); } catch (err) { /* rozłączone inaczej */ }
}

/** Część rozmowy z biblioteki (wejście albo wyjście dźwięku), która spełnia test — sama albo o poziom głębiej. */
function czesc(obiekt, test) {
  if (!obiekt) return null;
  try { if (test(obiekt)) return obiekt; } catch (err) { /* szukamy dalej */ }
  for (const k of Object.keys(obiekt)) { const v = obiekt[k]; try { if (v && typeof v === "object" && test(v)) return v; } catch (err) { /* dalej */ } }
  return null;
}
const wejscie = () => rozmowa && czesc(rozmowa.input, (x) => x.context && x.analyser && typeof x.context.createMediaStreamSource === "function");
/** Wycisza tylko własny mikrofon (ścieżkę), żeby druga osoba ze wspólnego pokoju nadal była słyszana przez przewodnika. */
export function wycisz(czy) { bramka.recznie(czy); zastosujBramke(bramka.stan()); }
/** Strumień głosu przewodnika (to, co gra w głośniku) albo null — do wysłania drugiej osobie. */
export function strumienAgenta() {
  const w = rozmowa && czesc(rozmowa.output, (x) => x.audioElement && x.audioElement.srcObject);
  return w ? w.audioElement.srcObject : null;
}
/** Dokłada drugi głos (drugą osobę ze wspólnego pokoju) do tego, co słyszy przewodnik; zwraca funkcję odłączającą albo null. */
export function dolozGlos(strumien) {
  const w = wejscie();
  if (!w || !strumien) return null;
  const zrodlo = w.context.createMediaStreamSource(strumien), brama = w.context.createGain();
  brama.gain.value = bramka.stan().drugi ? 1 : 0;                // głos drugiej osoby przechodzi przez bramkę echa
  zrodlo.connect(brama);
  brama.connect(w.analyser);
  bramyDrugiej.add(brama);
  return () => { bramyDrugiej.delete(brama); try { zrodlo.disconnect(); brama.disconnect(); } catch (err) { /* nic */ } };
}
/** Ustawienia mikrofonu przewodnika, jakie przyjęła przeglądarka (tłumienie echa itd.) — do diagnozy w konsoli. */
export function ustawieniaMikrofonu() {
  try {
    const w = wejscie(), t = w && w.inputStream && w.inputStream.getAudioTracks()[0];
    if (!t) return null;
    const u = t.getSettings();
    return { echoCancellation: u.echoCancellation, noiseSuppression: u.noiseSuppression, autoGainControl: u.autoGainControl, wlaczony: t.enabled };
  } catch (err) { return null; }
}

/** Mówi agentowi po cichu, co zmieniło się na ekranie (nie przerywa mu i nie wymusza odpowiedzi). */
export function kontekst(tekst) { try { if (rozmowa) rozmowa.sendContextualUpdate(String(tekst).slice(0, 1800)); } catch (err) { /* nic */ } }
