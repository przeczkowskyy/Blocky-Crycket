// Panel B&C w chmurze (D-223, D-217): nowy ekran panelu pod stałym adresem, dostępny także wtedy, gdy komputer z panelem
// jest wyłączony. To lekki eksport tylko do czytania (pliki statyczne z `publiczne/`) plus trzy rzeczy, których pliki nie
// umieją: bramka z kodem dostępu, wiadomość „kto wchodzi” i wydanie adresu rozmowy z przewodnikiem głosowym.
// Sekrety (wrangler secret put): KOD_DOSTEPU, ELEVENLABS_API_KEY. Zmienna: AGENT_ID. Niczego nie zapisuje.
const CIASTKO = "bc_wejscie";
const MIESIAC = 30 * 24 * 3600;
const OSOBY = ["Karol", "Paweł"];
const NAGLOWKI = {
  "Content-Security-Policy": "default-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; style-src 'self' 'unsafe-inline'; script-src 'self'; " +
    "connect-src 'self' https://api.elevenlabs.io wss://api.elevenlabs.io; worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
  "Referrer-Policy": "no-referrer",
  "X-Content-Type-Options": "nosniff",
  "X-Frame-Options": "DENY",
  "X-Robots-Tag": "noindex, nofollow",
};
const koder = new TextEncoder();

async function skrot(tekst) { return crypto.subtle.digest("SHA-256", koder.encode(String(tekst))); }
function szesnastkowo(bufor) { return [...new Uint8Array(bufor)].map((b) => b.toString(16).padStart(2, "0")).join(""); }
/** Porównanie w stałym czasie: obie wartości najpierw do skrótu tej samej długości. */
async function rowne(a, b) {
  const [x, y] = await Promise.all([skrot(a), skrot(b)]);
  return crypto.subtle.timingSafeEqual(x, y);
}
async function zeton(env) { return szesnastkowo(await skrot("bc-panel|wejscie|" + env.KOD_DOSTEPU)); }
function ciastko(request, nazwa) {
  const m = (request.headers.get("Cookie") || "").match(new RegExp("(?:^|;\\s*)" + nazwa + "=([^;]*)"));
  return m ? m[1] : "";
}
async function wpuszczony(request, env) {
  if (!env.KOD_DOSTEPU) return false;                           // bez ustawionego kodu panel jest zamknięty dla wszystkich
  const c = ciastko(request, CIASTKO);
  return !!c && rowne(c, await zeton(env));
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
  h1{margin:0;font-size:20px} p{margin:0;color:#979eb7;font-size:13.5px} label{display:flex;flex-direction:column;gap:6px;font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:#979eb7}
  input,select{height:46px;padding:0 14px;border-radius:12px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.05);color:#f1f2f8;font:inherit;font-size:16px}
  button{height:48px;border:0;border-radius:14px;background:#f5b82e;color:#1a1405;font:800 15px/1 system-ui,sans-serif;cursor:pointer;box-shadow:0 3px 0 #96690a}
  .blad{color:#ff8f5e;font-size:13.5px}
</style></head><body>
<form method="post" action="/wejscie">
  <h1>Panel B&amp;C</h1>
  <p>Podgląd panelu dla zespołu. Wpisz kod dostępu.</p>
  ${komunikat ? '<p class="blad">' + komunikat + "</p>" : ""}
  <label>Kto wchodzi<select name="kto">${OSOBY.map((o) => "<option>" + o + "</option>").join("")}</select></label>
  <label>Kod dostępu<input name="kod" type="password" autocomplete="current-password" required maxlength="80" autofocus></label>
  <button type="submit">Wejdź</button>
</form></body></html>`, status, "text/html; charset=utf-8");
}

async function wejscie(request, env) {
  if (Number(request.headers.get("Content-Length") || 0) > 2000) return stronaWejscia("Za długie dane.", 413);
  const formularz = await request.formData();
  const kod = String(formularz.get("kod") || ""), kto = String(formularz.get("kto") || "");
  if (!env.KOD_DOSTEPU || !(await rowne(kod, env.KOD_DOSTEPU))) {
    await new Promise((r) => setTimeout(r, 700));               // zgadywanie kodu ma być wolne
    return stronaWejscia("Zły kod dostępu.", 401);
  }
  const wspolne = "; Path=/; Max-Age=" + MIESIAC + "; Secure; SameSite=Lax";
  return odpowiedz("", 303, "text/plain; charset=utf-8", [
    ["Location", "/v2.html"],
    ["Set-Cookie", CIASTKO + "=" + (await zeton(env)) + wspolne + "; HttpOnly"],
    ["Set-Cookie", "bc_kto=" + encodeURIComponent(OSOBY.includes(kto) ? kto : "") + wspolne],
  ]);
}

async function adresRozmowy(env) {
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

export default {
  async fetch(request, env) {
    const url = new URL(request.url), sciezka = url.pathname, metoda = request.method;
    try {
      if (sciezka === "/wejscie") return metoda === "POST" ? wejscie(request, env) : stronaWejscia("", 200);
      if (!(await wpuszczony(request, env))) {
        const strona = metoda === "GET" && (request.headers.get("Accept") || "").includes("text/html");
        return strona ? stronaWejscia("", 401) : json({ blad: "Brak dostępu.", kod: "brak_dostepu" }, 401);
      }
      if (sciezka === "/api/przewodnik") {
        const jest = !!(env.ELEVENLABS_API_KEY && env.AGENT_ID);
        return json({ dostepny: jest, powod: jest ? "" : "przewodnik nie jest ustawiony w chmurze" });
      }
      if (sciezka === "/api/przewodnik/rozmowa") return metoda === "POST" ? adresRozmowy(env) : json({ blad: "Tylko POST." }, 405);
      if (metoda !== "GET" && metoda !== "HEAD") return json({ blad: "Podgląd w chmurze jest tylko do czytania." }, 405);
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
