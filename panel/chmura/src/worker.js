// Panel B&C w chmurze (D-223, D-217): nowy ekran panelu pod stałym adresem, dostępny także wtedy, gdy komputer z panelem
// jest wyłączony. Pliki ekranu i dane to lekki eksport (`publiczne/`), a serwer dokłada to, czego pliki nie umieją:
//   * wejście osobistym kodem (Karol i Paweł mają własne kody — kod mówi, kto wchodzi i kto podpisuje decyzje),
//   * adres rozmowy z przewodnikiem głosowym,
//   * zapis decyzji i odpowiedzi do skrzynki (baza D1); panel na komputerze odbiera skrzynkę, zapisuje w sejfie
//     z podpisem tej osoby i wypycha na GitHub. Do tego czasu ekran pokazuje te sprawy jako załatwione (nakładka).
// Sekrety (ustawia `python panel/narzedzia/chmura.py wdroz`): KOD_KAROL, KOD_PAWEL, KLUCZ_SKRZYNKI, ELEVENLABS_API_KEY.
const CIASTKO = "bc_wejscie";
const MIESIAC = 30 * 24 * 3600;
const OSOBY = [["Karol", "KOD_KAROL"], ["Paweł", "KOD_PAWEL"]];
const NAGLOWKI = {
  "Content-Security-Policy": "default-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; style-src 'self' 'unsafe-inline'; script-src 'self'; " +
    "connect-src 'self' https://api.elevenlabs.io wss://api.elevenlabs.io; worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
  "Referrer-Policy": "no-referrer",
  "X-Content-Type-Options": "nosniff",
  "X-Frame-Options": "DENY",
  "X-Robots-Tag": "noindex, nofollow",
};
const RX_RAPORT = /^r-\d{8}-\d{6}-[0-9a-f]{4}$/;
const koder = new TextEncoder();

async function skrot(tekst) { return crypto.subtle.digest("SHA-256", koder.encode(String(tekst))); }
function szesnastkowo(bufor) { return [...new Uint8Array(bufor)].map((b) => b.toString(16).padStart(2, "0")).join(""); }
/** Porównanie w stałym czasie: obie wartości najpierw do skrótu tej samej długości. */
async function rowne(a, b) {
  const [x, y] = await Promise.all([skrot(a), skrot(b)]);
  return crypto.subtle.timingSafeEqual(x, y);
}
async function zeton(indeks, kod) { return indeks + "." + szesnastkowo(await skrot("bc-panel|wejscie|" + indeks + "|" + kod)); }
function ciastko(request, nazwa) {
  const m = (request.headers.get("Cookie") || "").match(new RegExp("(?:^|;\\s*)" + nazwa + "=([^;]*)"));
  return m ? m[1] : "";
}
/** Imię osoby z ciasteczka wejścia albo "" (brak ciasteczka, zły kod, kod nieustawiony). */
async function ktoWchodzi(request, env) {
  const c = ciastko(request, CIASTKO), indeks = Number(c.split(".")[0]);
  const osoba = /^\d\.[0-9a-f]{64}$/.test(c) ? OSOBY[indeks] : null;
  if (!osoba || !env[osoba[1]]) return "";
  return (await rowne(c, await zeton(indeks, env[osoba[1]]))) ? osoba[0] : "";
}
function odpowiedz(tresc, status, typ, dodatkowe) {
  const naglowki = new Headers(Object.assign({ "Content-Type": typ, "Cache-Control": "no-store" }, NAGLOWKI));
  (dodatkowe || []).forEach(([k, v]) => naglowki.append(k, v));
  return new Response(tresc, { status: status, headers: naglowki });
}
const json = (obiekt, status) => odpowiedz(JSON.stringify(obiekt), status || 200, "application/json; charset=utf-8");

function stronaWejscia(komunikat, status) {
  return odpowiedz(`<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Panel B&amp;C — wejście</title>
<style>
  *{box-sizing:border-box} body{margin:0;min-height:100vh;display:grid;place-items:center;background:radial-gradient(60% 50% at 50% 100%,rgba(255,111,174,.22),transparent 70%),radial-gradient(50% 40% at 20% 0%,rgba(160,139,255,.25),transparent 70%),#06070d;color:#f1f2f8;font:500 15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;padding:20px}
  form{width:min(380px,100%);display:flex;flex-direction:column;gap:14px;padding:28px 26px;border-radius:24px;background:linear-gradient(180deg,rgba(19,21,36,.92),rgba(9,10,19,.95));box-shadow:0 0 0 1px rgba(160,139,255,.4),0 30px 70px rgba(0,0,0,.6),0 0 70px -14px rgba(160,139,255,.7)}
  h1{margin:0;font-size:20px} label{display:flex;flex-direction:column;gap:6px;font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:#979eb7}
  input{height:46px;padding:0 14px;border-radius:12px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.05);color:#f1f2f8;font:inherit;font-size:16px}
  button{height:48px;border:0;border-radius:14px;background:#f5b82e;color:#1a1405;font:800 15px/1 system-ui,sans-serif;cursor:pointer;box-shadow:0 3px 0 #96690a}
  .blad{margin:0;color:#ff8f5e;font-size:13.5px}
</style></head><body>
<form method="post" action="/wejscie">
  <h1>Panel B&amp;C</h1>
  ${komunikat ? '<p class="blad">' + komunikat + "</p>" : ""}
  <label>Twój kod<input name="kod" type="password" autocomplete="current-password" required maxlength="80" autofocus></label>
  <button type="submit">Wejdź</button>
</form></body></html>`, status, "text/html; charset=utf-8");
}

async function wejscie(request, env) {
  if (Number(request.headers.get("Content-Length") || 0) > 2000) return stronaWejscia("Za długie dane.", 413);
  const kod = String((await request.formData()).get("kod") || "").trim();
  let indeks = -1;
  for (let i = 0; i < OSOBY.length; i++) {                       // sprawdza wszystkie kody, żeby czas nie zdradzał, czyj pasuje
    const wzor = env[OSOBY[i][1]];
    if (wzor && (await rowne(kod, wzor))) indeks = i;
  }
  if (indeks < 0) {
    await new Promise((r) => setTimeout(r, 700));               // zgadywanie kodu ma być wolne
    return stronaWejscia("Zły kod.", 401);
  }
  const wspolne = "; Path=/; Max-Age=" + MIESIAC + "; Secure; SameSite=Lax";
  return odpowiedz("", 303, "text/plain; charset=utf-8", [
    ["Location", "/v2.html"],
    ["Set-Cookie", CIASTKO + "=" + (await zeton(indeks, env[OSOBY[indeks][1]])) + wspolne + "; HttpOnly"],
    ["Set-Cookie", "bc_kto=" + encodeURIComponent(OSOBY[indeks][0]) + wspolne],
  ]);
}

// Plan konta ElevenLabs bez kredytów (darmowy plan po wyczerpaniu) — rozmowa milczy, więc ekran ma wiedzieć o tym
// z góry i wrócić do trybu bez przewodnika. Odczyt pamiętany 10 minut w izolacie; błąd odczytu nie blokuje.
let limitPlanu = { t: 0, powod: "" };
async function powodLimitu(env) {
  if (Date.now() - limitPlanu.t < 600000) return limitPlanu.powod;
  let powod = "";
  try {
    const r = await fetch("https://api.elevenlabs.io/v1/user/subscription",
      { headers: { "xi-api-key": env.ELEVENLABS_API_KEY, Accept: "application/json" } });
    if (r.ok) {
      const d = await r.json();
      if (d && d.character_limit > 0 && d.character_count >= d.character_limit && !d.can_extend_character_limit) {
        const kiedy = d.next_character_count_reset_unix ? new Date(d.next_character_count_reset_unix * 1000).toLocaleDateString("pl-PL") : "?";
        powod = "wyczerpany limit planu ElevenLabs (" + (d.tier || "?") + ") — odnowi się " + kiedy + " albo po zmianie planu na płatny";
      }
    }
  } catch (e) { powod = ""; }
  limitPlanu = { t: Date.now(), powod };
  return powod;
}

// Przewodnik głosowy wyłączony od 8.12.2026 (D-253): minuta rozmowy kosztowała ok. 600 kredytów ElevenLabs.
// Kod zostaje uśpiony; włącza go zmienna PRZEWODNIK = "wlaczony" w wrangler.jsonc (i ponowne wdrożenie).
const POWOD_WYLACZONY = "przewodnik głosowy jest wyłączony (za drogi w ElevenLabs, D-253) — sprawy w Sesji załatwiacie kliknięciem";
const przewodnikWlaczony = (env) => env.PRZEWODNIK === "wlaczony";

async function adresRozmowy(env) {
  if (!przewodnikWlaczony(env)) return json({ blad: "Przewodnik głosowy jest wyłączony (D-253)." }, 503);
  if (!env.ELEVENLABS_API_KEY || !env.AGENT_ID) return json({ blad: "Przewodnik głosowy nie jest tu ustawiony." }, 503);
  const r = await fetch("https://api.elevenlabs.io/v1/convai/conversation/get-signed-url?agent_id=" + encodeURIComponent(env.AGENT_ID),
    { headers: { "xi-api-key": env.ELEVENLABS_API_KEY, Accept: "application/json" } });
  if (!r.ok) {
    console.error(JSON.stringify({ zdarzenie: "przewodnik_blad_uslugi", status: r.status }));
    return json({ blad: "ElevenLabs odpowiedział błędem " + r.status + "." }, 502);
  }
  const d = await r.json();
  if (!d || typeof d.signed_url !== "string" || !d.signed_url.startsWith("wss://")) return json({ blad: "ElevenLabs nie zwrócił adresu rozmowy." }, 502);
  console.log(JSON.stringify({ zdarzenie: "przewodnik_rozmowa" }));
  return json({ signed_url: d.signed_url });
}

/** Ciało żądania jako obiekt JSON (do 10 KB) albo null. */
async function cialo(request) {
  const tekst = await request.text();
  if (tekst.length > 10000) return null;
  try { const d = JSON.parse(tekst || "{}"); return d && typeof d === "object" && !Array.isArray(d) ? d : null; } catch (err) { return null; }
}
async function doSkrzynki(env, kto, typ, cel, dane) {
  const id = crypto.randomUUID(), czas = new Date().toISOString();
  await env.DB.prepare("INSERT INTO skrzynka (id, czas, kto, typ, cel, dane, odebrano) VALUES (?, ?, ?, ?, ?, ?, 0)").bind(id, czas, kto, typ, cel, JSON.stringify(dane)).run();
  console.log(JSON.stringify({ zdarzenie: "skrzynka_wpis", typ: typ, cel: cel, kto: kto }));
  return json({ ok: true, id: id, w_chmurze: true });
}
async function zapisDecyzji(request, env, kto, raport) {
  const d = await cialo(request);
  if (!RX_RAPORT.test(raport) || !d) return json({ blad: "Niepoprawne dane decyzji." }, 400);
  const komentarz = String(d.komentarz || "").trim();
  if (d.wartosc !== "zaakceptowane" && d.wartosc !== "do_poprawy") return json({ blad: "Decyzja musi być: zaakceptowane albo do_poprawy." }, 400);
  if (komentarz.length > 2000) return json({ blad: "Komentarz jest za długi." }, 400);
  return doSkrzynki(env, kto, "decyzja", raport, { wartosc: d.wartosc, komentarz: komentarz });
}
async function zapisOdpowiedzi(request, env, kto, nr) {
  const d = await cialo(request), tekst = String((d && d.tekst) || "").trim();
  if (!d || tekst.length < 2 || tekst.length > 4000) return json({ blad: "Odpowiedź musi mieć od 2 do 4000 znaków." }, 400);
  return doSkrzynki(env, kto, "odpowiedz", String(Number(nr)), { tekst: tekst });
}
/** Stan decyzji, który osoba widziała na ekranie (status i pierwszy podpis) — panel porównuje go z Rejestrem przed zapisem. */
function wobecZ(w) {
  if (!w || typeof w !== "object") return null;
  const status = String(w.status || ""), kto = String(w.kto || "").trim(), data = String(w.data || "");
  if ((status !== "zatwierdzona" && status !== "odrzucona") || !kto || kto.length > 60 || !/^\d{4}-\d{2}-\d{2}$/.test(data)) return null;
  return { status: status, kto: kto, data: data };
}
/** Odpowiedź drugiej osoby na decyzję z jednym podpisem (D-043): zgoda, sprzeciw albo rozmowa. */
async function zapisPotwierdzenia(request, env, kto, ident) {
  const d = await cialo(request), wobec = d && wobecZ(d.wobec), powod = String((d && d.uzasadnienie) || "").trim();
  if (!d || ["zgoda", "sprzeciw", "rozmowa"].indexOf(d.odpowiedz) < 0) return json({ blad: "Odpowiedź musi być: zgoda, sprzeciw albo rozmowa." }, 400);
  if (powod.length > 1000) return json({ blad: "Uzasadnienie jest za długie." }, 400);
  if (!wobec) return json({ blad: "Brakuje stanu decyzji — odśwież stronę i spróbuj jeszcze raz." }, 400);
  return doSkrzynki(env, kto, "potwierdzenie", ident, { odpowiedz: d.odpowiedz, uzasadnienie: powod, wobec: wobec });
}
/** W chmurze status decyzji można zmienić tylko na „nieaktualna” (porządkowanie kolejki potwierdzeń). */
async function zapisNieaktualnej(request, env, kto, ident) {
  const d = await cialo(request), wobec = d && wobecZ(d.wobec);
  if (!d || d.status !== "nieaktualna") return json({ blad: "W chmurze decyzję można tylko oznaczyć jako nieaktualną." }, 400);
  if (!wobec) return json({ blad: "Brakuje stanu decyzji — odśwież stronę i spróbuj jeszcze raz." }, 400);
  return doSkrzynki(env, kto, "status", ident, { status: "nieaktualna", wobec: wobec });
}
/** Ustalenie powiedziane na głos w rozmowie z przewodnikiem (D-246): panel na komputerze zapisze je jako nową decyzję. */
async function zapisUstalenia(request, env, kto) {
  const d = await cialo(request), tytul = String((d && d.tytul) || "").trim(), tresc = String((d && d.tresc) || "").trim(), gra = String((d && d.gra) || "").trim();
  if (!d || tytul.length < 3 || tytul.length > 120) return json({ blad: "Tytuł ustalenia musi mieć od 3 do 120 znaków." }, 400);
  if (tresc.length < 3 || tresc.length > 1500) return json({ blad: "Treść ustalenia musi mieć od 3 do 1500 znaków." }, 400);
  if (gra && !/^[a-z][a-z0-9-]{0,30}$/.test(gra)) return json({ blad: "Niepoprawna gra." }, 400);
  return doSkrzynki(env, kto, "ustalenie", "", { tytul: tytul, tresc: tresc, gra: gra });
}
/** Wpisy, których panel na komputerze jeszcze nie odebrał — ekran pokazuje te sprawy jako załatwione. */
async function nakladka(env) {
  const w = await env.DB.prepare("SELECT typ, cel, kto, czas FROM skrzynka WHERE odebrano = 0 ORDER BY czas LIMIT 500").all();
  return json({ wpisy: w.results || [] });
}
/** Dla panelu na komputerze (nagłówek z kluczem skrzynki): lista nieodebranych wpisów i potwierdzenie odbioru. */
async function skrzynka(request, env, sciezka) {
  if (!env.KLUCZ_SKRZYNKI || !(await rowne(request.headers.get("X-BC-Skrzynka") || "", env.KLUCZ_SKRZYNKI))) return json({ blad: "Brak dostępu." }, 401);
  if (sciezka === "/api/chmura/skrzynka" && request.method === "GET") {
    const w = await env.DB.prepare("SELECT id, czas, kto, typ, cel, dane FROM skrzynka WHERE odebrano = 0 ORDER BY czas LIMIT 200").all();
    return json({ wpisy: (w.results || []).map((x) => Object.assign({}, x, { dane: JSON.parse(x.dane || "{}") })) });
  }
  if (sciezka === "/api/chmura/skrzynka/odebrano" && request.method === "POST") {
    const d = await cialo(request), ids = d && Array.isArray(d.ids) ? d.ids.filter((x) => typeof x === "string" && /^[0-9a-f-]{36}$/.test(x)).slice(0, 200) : [];
    if (!ids.length) return json({ blad: "Brak identyfikatorów." }, 400);
    await env.DB.batch(ids.map((id) => env.DB.prepare("UPDATE skrzynka SET odebrano = 1 WHERE id = ?").bind(id)));
    return json({ ok: true, odebrano: ids.length });
  }
  return json({ blad: "Nie ma takiej trasy." }, 404);
}

// ---------------------------------------------------------------- wspólny pokój: kto jest, połączenie głosowe, wspólna scena
// Dwie osoby (Karol i Paweł) spotykają się tutaj niezależnie od tego, czy weszły przez adres w chmurze, czy z panelu
// na komputerze (ten dzwoni z innego adresu — stąd nagłówki CORS i żeton w nagłówku zamiast ciasteczka).
// Sam głos idzie bezpośrednio między przeglądarkami (WebRTC); serwer przenosi tylko krótkie wiadomości zestawiające.
const RX_LOKALNY = /^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/;
function naglowkiCors(request) {
  const skad = request.headers.get("Origin") || "";
  return RX_LOKALNY.test(skad) ? [["Access-Control-Allow-Origin", skad], ["Vary", "Origin"], ["Access-Control-Allow-Headers", "Content-Type, X-BC-Wejscie"],
    ["Access-Control-Allow-Methods", "POST, OPTIONS"], ["Access-Control-Max-Age", "600"]] : [];
}
async function pokoj(request, env, kto, sciezka) {
  const cors = naglowkiCors(request), odp = (obiekt, status) => odpowiedz(JSON.stringify(obiekt), status || 200, "application/json; charset=utf-8", cors);
  if (request.method !== "POST") return odp({ blad: "Tylko POST." }, 405);
  const d = await cialo(request);
  if (!d) return odp({ blad: "Niepoprawne dane." }, 400);
  const teraz = Date.now();
  if (sciezka === "/api/pokoj/puls") {
    const po = Number.isInteger(d.po) && d.po >= 0 ? d.po : 0;
    const wyniki = await env.DB.batch([
      env.DB.prepare("INSERT INTO pokoj_osoby (kto, widziany, w_rozmowie, prowadzi) VALUES (?1, ?2, ?3, ?4) ON CONFLICT(kto) DO UPDATE SET widziany = ?2, w_rozmowie = ?3, prowadzi = ?4")
        .bind(kto, teraz, d.w_rozmowie ? 1 : 0, d.w_rozmowie && d.prowadzi ? 1 : 0),
      env.DB.prepare("SELECT kto, widziany, w_rozmowie, prowadzi FROM pokoj_osoby"),
      env.DB.prepare("SELECT wersja, kto, sprawa, pokoj FROM pokoj_scena WHERE id = 1"),
      env.DB.prepare("SELECT nr, od, dane FROM pokoj_sygnaly WHERE do = ?1 AND nr > ?2 AND czas > ?3 ORDER BY nr LIMIT 60").bind(kto, po, teraz - 120000),
    ]);
    const osoby = (wyniki[1].results || []).map((o) => ({ kto: o.kto, w_panelu: teraz - o.widziany < 50000, w_rozmowie: !!o.w_rozmowie && teraz - o.widziany < 15000,
      prowadzi: !!o.prowadzi && !!o.w_rozmowie && teraz - o.widziany < 15000 })).filter((o) => o.w_panelu);
    return odp({ ja: kto, osoby: osoby, scena: (wyniki[2].results || [])[0] || null, sygnaly: (wyniki[3].results || []).map((s) => ({ nr: s.nr, od: s.od, dane: JSON.parse(s.dane) })) });
  }
  if (sciezka === "/api/pokoj/sygnal") {
    const adresat = OSOBY.map((o) => o[0]).find((imie) => imie === d.do && imie !== kto), dane = JSON.stringify(d.dane || null);
    if (!adresat || dane.length > 9000) return odp({ blad: "Niepoprawny sygnał." }, 400);
    await env.DB.batch([
      env.DB.prepare("INSERT INTO pokoj_sygnaly (czas, od, do, dane) VALUES (?, ?, ?, ?)").bind(teraz, kto, adresat, dane),
      env.DB.prepare("DELETE FROM pokoj_sygnaly WHERE czas < ?").bind(teraz - 300000),
    ]);
    return odp({ ok: true });
  }
  if (sciezka === "/api/pokoj/scena") {
    const sprawa = typeof d.sprawa === "string" ? d.sprawa.slice(0, 60) : null, ktory = typeof d.pokoj === "string" ? d.pokoj.slice(0, 20) : null;
    await env.DB.prepare("INSERT INTO pokoj_scena (id, wersja, kto, sprawa, pokoj, czas) VALUES (1, 1, ?1, ?2, ?3, ?4) ON CONFLICT(id) DO UPDATE SET wersja = wersja + 1, kto = ?1, " +
      "sprawa = COALESCE(?2, sprawa), pokoj = COALESCE(?3, pokoj), czas = ?4").bind(kto, sprawa, ktory, teraz).run();
    return odp({ ok: true });
  }
  return odp({ blad: "Nie ma takiej trasy." }, 404);
}
/** Osoba z żetonu w nagłówku (panel na komputerze) — ten sam żeton, który przeglądarka w chmurze trzyma w ciasteczku. */
async function ktoZNaglowka(request, env) {
  const z = request.headers.get("X-BC-Wejscie") || "", indeks = Number(z.split(".")[0]);
  const osoba = /^\d\.[0-9a-f]{64}$/.test(z) ? OSOBY[indeks] : null;
  if (!osoba || !env[osoba[1]]) return "";
  return (await rowne(z, await zeton(indeks, env[osoba[1]]))) ? osoba[0] : "";
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url), sciezka = url.pathname, metoda = request.method;
    try {
      if (sciezka === "/wejscie") return metoda === "POST" ? wejscie(request, env) : stronaWejscia("", 200);
      if (sciezka.startsWith("/api/chmura/skrzynka")) return skrzynka(request, env, sciezka);
      if (sciezka.startsWith("/api/pokoj/") && metoda === "OPTIONS") return odpowiedz("", 204, "text/plain; charset=utf-8", naglowkiCors(request));
      const kto = (await ktoWchodzi(request, env)) || (sciezka.startsWith("/api/pokoj/") ? await ktoZNaglowka(request, env) : "");
      if (kto && sciezka.startsWith("/api/pokoj/")) return pokoj(request, env, kto, sciezka);
      if (!kto) {
        const strona = metoda === "GET" && (request.headers.get("Accept") || "").includes("text/html");
        return strona ? stronaWejscia("", 401) : json({ blad: "Brak dostępu.", kod: "brak_dostepu" }, 401);
      }
      if (sciezka === "/api/przewodnik") {
        if (!przewodnikWlaczony(env)) return json({ dostepny: false, powod: POWOD_WYLACZONY, wylaczony: true });
        const jest = !!(env.ELEVENLABS_API_KEY && env.AGENT_ID);
        const limit = jest ? await powodLimitu(env) : "";
        if (limit) return json({ dostepny: false, powod: limit, limit: true });
        return json({ dostepny: jest, powod: jest ? "" : "przewodnik nie jest ustawiony w chmurze" });
      }
      if (sciezka === "/api/przewodnik/rozmowa") return metoda === "POST" ? adresRozmowy(env) : json({ blad: "Tylko POST." }, 405);
      if (sciezka === "/api/chmura/nakladka" && metoda === "GET") return nakladka(env);
      let m = /^\/api\/raporty\/([^/]{1,40})\/decyzja$/.exec(sciezka);
      if (m && metoda === "POST") return zapisDecyzji(request, env, kto, m[1]);
      m = /^\/api\/sejf\/pytania\/(\d{1,4})\/odpowiedz$/.exec(sciezka);
      if (m && metoda === "POST") return zapisOdpowiedzi(request, env, kto, m[1]);
      if (sciezka === "/api/sejf/decyzje/nowa" && metoda === "POST") return zapisUstalenia(request, env, kto);
      m = /^\/api\/sejf\/decyzje\/(D-\d{1,4})\/(potwierdzenie|status)$/.exec(sciezka);
      if (m && metoda === "POST") return m[2] === "status" ? zapisNieaktualnej(request, env, kto, m[1]) : zapisPotwierdzenia(request, env, kto, m[1]);
      if (metoda !== "GET" && metoda !== "HEAD") return json({ blad: "Tej zmiany nie da się zrobić w chmurze — zrób ją w panelu na komputerze." }, 405);
      if (sciezka === "/" || sciezka === "/index.html") return odpowiedz("", 302, "text/plain; charset=utf-8", [["Location", "/v2.html"]]);
      const plik = await env.ASSETS.fetch(request);
      const wynik = new Response(plik.body, plik);
      Object.keys(NAGLOWKI).forEach((k) => wynik.headers.set(k, NAGLOWKI[k]));
      if (/\.(html|json)$/.test(sciezka)) wynik.headers.set("Cache-Control", "no-cache");
      return wynik;
    } catch (err) {
      console.error(JSON.stringify({ zdarzenie: "blad", sciezka: sciezka, komunikat: String((err && err.message) || err).slice(0, 300) }));
      return json({ blad: "Błąd serwera panelu w chmurze." }, 500);
    }
  },
};
