// Przewodnik głosowy (ElevenLabs Agents, D-223): rozmowa idzie wprost z przeglądarki do ElevenLabs, a agent steruje
// ekranem przez narzędzia wykonywane tutaj, w przeglądarce. Klucz usługi zostaje na serwerze panelu — ekran dostaje
// tylko jednorazowy adres rozmowy. Biblioteka ElevenLabs leży lokalnie w v2/elevenlabs/ (zabezpieczenia panelu nie
// wpuszczają skryptów z internetu) i wczytuje się dopiero przy pierwszej rozmowie.
let rozmowa = null, wczytywanie = null, tryb = "wyl";          // wyl | laczy | slucha | mowi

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
      onModeChange: (m) => { if (!rozmowa && tryb === "wyl") return; tryb = m && m.mode === "speaking" ? "mowi" : "slucha"; o.naTryb && o.naTryb(tryb); },
      onMessage: (w) => { if (w && w.message) o.naWypowiedz && o.naWypowiedz({ kto: (w.role || w.source) === "user" ? "ty" : "agent", tekst: String(w.message) }); },
      onUnhandledClientToolCall: (w) => { o.naWypowiedz && o.naWypowiedz({ kto: "system", tekst: "Agent chciał użyć nieznanego narzędzia: " + ((w && w.tool_name) || "?") }); },
      onError: (komunikat) => { o.naBlad && o.naBlad(String(komunikat || "błąd rozmowy")); },
      onDisconnect: (d) => koniec(d && d.reason === "error" ? d.message || "błąd połączenia" : ""),
    });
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

export function wycisz(czy) { try { if (rozmowa) rozmowa.setMicMuted(!!czy); } catch (err) { /* nic */ } }

/** Mówi agentowi po cichu, co zmieniło się na ekranie (nie przerywa mu i nie wymusza odpowiedzi). */
export function kontekst(tekst) { try { if (rozmowa) rozmowa.sendContextualUpdate(String(tekst).slice(0, 1800)); } catch (err) { /* nic */ } }
