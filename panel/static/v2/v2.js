// Panel v2 — jeden ekran („mapa studia”): pięć pokojów, kamera wlatuje w pokój, przewodnik głosowy prowadzi (D-217, D-220, D-223).
// Czyta te same trasy GET co dotychczasowy panel (działa też w lustrze tylko do czytania); zapisuje tylko decyzje o raportach.
import { api, plik, enc, STATYCZNY } from "../wspolne/api.js";
import { Sluch, mow, ucisz, maMowe, maSluch, rozpoznajKomende, ustawSilnikMowy, odtworz, podzielNaZdania, sluchajMowienia } from "./glos.js";
import { Rozmowa, mozliwosci } from "../wspolne/rozmowa.js";
import "./tlo3d.js";
import { ustawZrodloKuli } from "./kula3d.js";
import * as przewodnik from "./przewodnik.js";
import * as wspolny from "./pokoj.js";

const BEZ_ZAPISU = STATYCZNY && window.BC_CHMURA !== true;       // lustro tylko do czytania; w chmurze zapis idzie do skrzynki

const POKOJE = {
  dzis: { t: "Dziś", h: "var(--zloto)", ik: "dzis", poz: [0, 0] },
  sesja: { t: "Sesja", h: "var(--fiolet)", ik: "mik", poz: [0, 1] },
  wytwornia: { t: "Wytwórnia", h: "var(--limonka)", ik: "pomysl", poz: [1, 0] },
  plan: { t: "Plan gry", h: "var(--koral)", ik: "plan", poz: [1, 1] },
  marketing: { t: "Marketing", h: "var(--roz)", ik: "klip", poz: [1, 2] },
};
const KOLEJ = Object.keys(POKOJE);
const KOLOR_DZIALU = { Raporty: "var(--blekit)", "Starsze raporty": "#7f8aa8", "Kuźnia": "var(--koral)", Gra: "var(--limonka)", "Panel i zasady": "var(--zloto)", Marketing: "var(--roz)" };
const KOLOR_OSOBY = { karol: "var(--zloto)", pawel: "var(--fiolet)", razem: "#e6e9f5", raporty: "var(--blekit)" };
const NAZWA_OSOBY = { karol: "Karol", pawel: "Paweł", razem: "razem", raporty: "raporty" };
const DNI = ["nd", "pn", "wt", "śr", "czw", "pt", "sob"];
const DNI_PELNE = ["niedziela", "poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota"];
const MIESIACE = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września", "października", "listopada", "grudnia"];
const DOBA = 86400000;
const HARMONOGRAM = "B&C/Produkcja/Harmonogram.md";
const DZIAL_DECYZJI = "Decyzje do potwierdzenia";               // decyzje z jednym podpisem, które czekają na osobę patrzącą
const STARE_RAPORTY_MS = 3 * DOBA;                             // raporty czekające dłużej idą na koniec kolejki Sesji

const stan = { d: null, m: null, gra: "wszystkie", otwarty: null, sprawa: 0, licznik: 0, wizyta: null,
  prowadzi: false, sluch: null, sluchStan: "", napisy: [], czeka: null, dzialMowiony: null,
  scena: { jest: null, wersja: 0, moja: 0, zapisy: null, obce: null }, zdanie: null, zdanieCzekam: null,
  rozmowa: null, pokoj: null, glos: "", glosy: null,
  przew: { dostepny: false, powod: "", agent: "", ty: "", wyciszony: false },
  medium: 0, mediumDla: null,                                    // który obraz albo film bieżącej sprawy jest na karcie
  kolejnosc: null,                                               // w rozmowie z przewodnikiem: identyfikatory spraw w kolejności z jej początku
  nakladka: { raporty: {}, pytania: {}, decyzje: {} } };                       // w chmurze: sprawy już tam rozstrzygnięte, których panel jeszcze nie odebrał
const $ = (id) => document.getElementById(id);
const plansza = $("plansza"), widok = $("widok"), przewijak = $("przewijak"), szczegol = $("szczegol"), mapka = $("mapka");
const sasiadL = $("sasiad-l"), sasiadP = $("sasiad-p");
const bezRuchu = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const CZAS = bezRuchu ? 0 : 560;

// ---------------------------------------------------------------- drobne narzędzia
function e(s) { return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;"); }
function ik(n) { return '<svg class="ik"><use href="#i-' + n + '"/></svg>'; }
function kula(kl) { return '<canvas class="orb ' + (kl || "") + '" aria-hidden="true"></canvas>'; }   // kula przewodnika (kula3d.js)
function dwie(n) { return ("0" + n).slice(-2); }
function godzina(iso) { const t = new Date(iso); return isNaN(t) ? "" : dwie(t.getHours()) + ":" + dwie(t.getMinutes()); }
function czysty(md) {
  return String(md || "").replace(/\[\[[^\]|]*\|([^\]]*)\]\]/g, "$1").replace(/\[\[([^\]]*)\]\]/g, "$1").replace(/\*\*|__|`/g, "").replace(/^\s*[-*]\s+/gm, "• ").trim();
}
function skroc(t, n) { t = String(t || ""); return t.length > n ? t.slice(0, n - 1).replace(/\s+\S*$/, "") + "…" : t; }
function inicjal(kto) { return (String(kto || "?").trim()[0] || "?").toUpperCase(); }
function ktoOdpowiada(tytul) {
  const m = /^\s*((?:Karol|Paweł)(?:\s*(?:,|i)\s*(?:Karol|Paweł))?)\s*:/.exec(tytul || "");
  if (!m) return "razem";
  const k = /Karol/.test(m[1]), p = /Paweł/.test(m[1]);
  return k && p ? "razem" : k ? "karol" : "pawel";
}
function bezImienia(t) {
  return String(t || "").replace(/^\s*(?:Karol|Paweł)(?:\s*(?:,|i)\s*(?:Karol|Paweł))?\s*:\s*/, "").replace(/^./, (c) => c.toUpperCase());
}
function dzialPytania(q) {
  const t = (q.tytul || "").toLowerCase();
  if (/ku[źz]ni|enchant|zakl[ęe]/.test(t)) return "Kuźnia";
  if (/marketing|klip|seri[ai]|tiktok|instagram/.test(t)) return "Marketing";
  if (q.gra === "wspolne" || /panel|sesj|decyzj|zasad/.test(t)) return "Panel i zasady";
  return "Gra";
}
function grzanka(tekst, blad) {
  const g = document.createElement("div");
  g.className = "grzanka" + (blad ? " blad" : "");
  g.setAttribute("role", "status");
  g.textContent = tekst;
  document.body.appendChild(g);
  setTimeout(() => g.remove(), blad ? 6000 : 3200);
}

// ---------------------------------------------------------------- dane
async function pobierz(sciezka) {
  try { return await api(sciezka, { czas: 25000 }); } catch (err) { return null; }
}
async function wczytaj() {
  const [plan, raporty, prace, wyt, obec, mkt, ja, konf, harm] = await Promise.all([
    pobierz("/api/sejf/plan"), pobierz("/api/raporty"), pobierz("/api/prace"), pobierz("/api/wytwornia"), pobierz("/api/obecnosc"),
    pobierz("/api/marketing/podsumowanie"), pobierz("/api/ja"), pobierz("/api/konfiguracja"),
    pobierz("/api/sejf/notatka?sciezka=" + enc(HARMONOGRAM)),
  ]);
  let marketing = mkt;
  if (!marketing) {                                          // starszy serwer: bez trasy podsumowania
    const m = await pobierz("/api/marketing");
    if (m) {
      const czeka = (m.klipy || []).filter((k) => k.stan === "do_akceptacji");
      marketing = { czeka: czeka.length, najnowszy: czeka[0] || (m.klipy || [])[0] || null, budzet: m.budzet || null, postiz: m.postiz || null };
    }
  }
  if (window.BC_CHMURA === true) {
    const n = await chmura("/api/chmura/nakladka").catch(() => null);
    if (n) {
      const nk = { raporty: {}, pytania: {}, decyzje: {} };
      (n.wpisy || []).forEach((w) => { if (w.typ !== "ustalenie") (w.typ === "decyzja" ? nk.raporty : w.typ === "odpowiedz" ? nk.pytania : nk.decyzje)[w.cel] = true; });
      stan.nakladka = nk;
    }
  }
  return { plan, raporty, prace, wyt, obec, mkt: marketing, ja, konf, harm, nakladka: JSON.stringify(stan.nakladka) };
}

function kanon(t) { return (String(t || "").trim().split(/\s+/)[0] || "").toLowerCase().replace(/ł/g, "l").normalize("NFD").replace(/[\u0300-\u036f]/g, ""); }   // „Paweł Nowak” → „pawel”, jak w bc/sejf.py
function dzienKrotko(napis) { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(napis || ""); return m ? +m[3] + "." + +m[2] : ""; }
function dzienOd(napis) { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(napis || ""); return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null; }
function harmonogram(md) {
  if (!md) return null;
  const prem = /Premiera robocza:\s*(\d{4}-\d{2}-\d{2})(?:\s*[–—-]\s*(\d{4}-\d{2}-\d{2}))?/.exec(md);
  const wiersze = [];
  md.split("\n").forEach((l) => {
    const k = l.split("|").map((x) => x.trim());
    const od = dzienOd(k[3]), doo = dzienOd(k[4]);
    if (k.length >= 6 && od && doo && doo >= od) wiersze.push({ n: k[1], kto: k[2], od: od, do: doo });
  });
  const premOd = prem ? dzienOd(prem[1]) : null, premDo = prem ? dzienOd(prem[2] || prem[1]) : null;
  if (!wiersze.length && !premOd) return null;
  const dzis = new Date(); dzis.setHours(0, 0, 0, 0);
  let t0 = dzis.getTime(), t1 = premDo ? premDo.getTime() + DOBA : dzis.getTime() + 7 * DOBA;
  wiersze.forEach((w) => { t0 = Math.min(t0, w.od.getTime()); t1 = Math.max(t1, w.do.getTime() + DOBA); });
  const dni = [];
  for (let t = t0; t < t1 && dni.length < 21; t += DOBA) { const d = new Date(t); dni.push({ t: t, napis: DNI[d.getDay()] + " " + d.getDate() }); }
  const poz = (t) => Math.max(0, Math.min(100, ((t - t0) / (t1 - t0)) * 100));
  return { wiersze, premOd, premDo, dni, poz, doPremiery: premOd ? Math.max(0, Math.ceil((premOd.getTime() - Date.now()) / DOBA)) : null };
}
function wlasciciel(kto) {
  const k = /karol/i.test(kto) && !/agent/i.test(kto), p = /pawe[łl]/i.test(kto) && !/agent/i.test(kto);
  if (k && p) return { lit: "K+P", k: "var(--zloto)" };
  if (k) return { lit: "K", k: "var(--zloto)" };
  if (p) return { lit: "P", k: "var(--fiolet)" };
  return { lit: "A", k: "var(--blekit)" };
}

function zbuduj(d) {
  const w = (o) => stan.gra === "wszystkie" || !o.gra || o.gra === stan.gra;
  const plan = d.plan || {};
  const pytania = (plan.pytania || []).filter((q) => q.otwarte && !q.nieaktualne && w(q) && !stan.nakladka.pytania[q.nr]);
  const wszystkieRaporty = ((d.raporty || {}).raporty || []).filter(w);
  const obrazRaportu = (r) => (r.zrzuty && r.zrzuty.length ? plik("/api/raporty/" + enc(r.id) + "/plik/" + enc(r.zrzuty[0])) : null);
  // D-246 (7.12.2026): wdrożone = przyjęte. W Sesji są tylko raporty z pytaniem o przyszłość (rodzaj „pytanie”);
  // raporty z wdrożeń i informacje zostają w historii raportów, ale nie czekają na akceptację.
  let sprawy = wszystkieRaporty.filter((r) => r.status === "czeka" && r.rodzaj === "pytanie" && !stan.nakladka.raporty[r.id]).map((r) => ({
    typ: "raport", id: r.id, dzial: Date.now() - Date.parse(r.czas) > STARE_RAPORTY_MS ? "Starsze raporty" : "Raporty", tytul: r.tytul, pytanie: r.pytanie || "", opis: czysty(r.opis_md), czas: r.czas, autor: r.kto, obraz: obrazRaportu(r), osoba: "raporty",
    media: (r.filmy || []).map((n) => ({ film: true, adres: plik("/api/raporty/" + enc(r.id) + "/plik/" + enc(n)) }))
      .concat((r.zrzuty || []).map((n) => ({ film: false, adres: plik("/api/raporty/" + enc(r.id) + "/plik/" + enc(n)) }))),
  })).concat(pytania.map((q) => ({
    typ: "pytanie", id: "p" + q.nr, nr: q.nr, dzial: dzialPytania(q), tytul: bezImienia(q.tytul), opis: czysty(q.tresc_md), osoba: ktoOdpowiada(q.tytul), obraz: null,
  })));
  // decyzje z jednym podpisem (D-043): w kolejce są te, które czekają na osobę patrzącą — od najnowszych, na samym końcu.
  // Od 7.12.2026 (D-248) jeden podpis wystarcza: serwer nie zwraca `czeka_na`, więc ta część kolejki jest pusta.
  const jaKto = kanon((window.BC_CHMURA === true && ktoWChmurze()) || (d.ja || {}).kto);
  const czekajace = (plan.decyzje || []).filter((x) => x.czeka_na && x.zdecydowal && w(x) && !stan.nakladka.decyzje[x.id]);
  const numerD = (x) => parseInt(String(x.id).slice(2), 10) || 0;
  sprawy = sprawy.concat(czekajace.filter((x) => jaKto && kanon(x.czeka_na) === jaKto).sort((a, b) => numerD(b) - numerD(a)).map((x) => ({
    typ: "decyzja", id: x.id, dzial: DZIAL_DECYZJI, tytul: x.id + " · " + x.tytul, opis: czysty(String(x.opis_md || "").replace(/^Gra:\s*\S+\s*$/m, "")), osoba: jaKto === "karol" ? "karol" : "pawel", obraz: null,
    pytanie: String(x.zdecydowal.kto || "").trim().split(/\s+/)[0] + (x.status === "odrzucona" ? " odrzucił " : " zatwierdził ") + dzienKrotko(x.zdecydowal.data) + ". Potwierdzasz?",
    wobec: { status: x.status, kto: x.zdecydowal.kto || "", data: x.zdecydowal.data || "" },
  })));
  const naPodpis = czekajace.filter((x) => !jaKto || kanon(x.czeka_na) !== jaKto).length;   // czekają na drugą osobę — nie moja kolejka
  const nazwy = [];
  sprawy.forEach((s) => { if (nazwy.indexOf(s.dzial) < 0) nazwy.push(s.dzial); });
  const stare = nazwy.indexOf("Starsze raporty");
  if (stare >= 0) nazwy.push(nazwy.splice(stare, 1)[0]);       // najpierw świeże raporty i pytania, zaległe raporty na końcu
  const zaDec = nazwy.indexOf(DZIAL_DECYZJI);
  if (zaDec >= 0) nazwy.push(nazwy.splice(zaDec, 1)[0]);       // decyzje do potwierdzenia po wszystkim innym
  sprawy = nazwy.reduce((lista, n) => lista.concat(sprawy.filter((s) => s.dzial === n)), []);
  if (stan.kolejnosc) {                                         // w trakcie rozmowy kolejka się nie przestawia (D-246): nowe sprawy na koniec
    sprawy.forEach((s) => { if (stan.kolejnosc.indexOf(s.id) < 0) stan.kolejnosc.push(s.id); });
    sprawy = sprawy.slice().sort((a, b) => stan.kolejnosc.indexOf(a.id) - stan.kolejnosc.indexOf(b.id));
  }
  const dzialy = nazwy.map((n) => ({ n: n, k: KOLOR_DZIALU[n] || "var(--fiolet)", sprawy: sprawy.filter((s) => s.dzial === n) }));
  const licz = { karol: 0, pawel: 0, razem: 0, raporty: 0, decyzje: 0 };
  sprawy.forEach((s) => { licz[s.osoba] += 1; if (s.typ === "decyzja") licz.decyzje += 1; });

  const odKiedy = stan.wizyta ? Date.parse(stan.wizyta) : Date.now() - 6 * 3600000;
  const poCzasie = wszystkieRaporty.slice().sort((a, b) => Date.parse(b.czas) - Date.parse(a.czas));
  const nowe = poCzasie.filter((r) => Date.parse(r.czas) > odKiedy);
  const nowosci = (nowe.length ? nowe : poCzasie).slice(0, 5).map((r) => ({ t: r.tytul, g: godzina(r.czas), obraz: obrazRaportu(r) }));

  const prace = ((d.prace || {}).prace || []).concat((d.prace || {}).inni || []).filter((p) => p.stan === "w_toku" && !p.nieaktualna);
  const zadania = [];
  ((plan.zadania || {}).sekcje || []).forEach((s) => (s.pozycje || []).forEach((z) => { if (!z.zrobione && w(z)) zadania.push(z); }));
  const imie = String((d.ja || {}).kto || "").split(" ")[0];
  const pilne = zadania.filter((z) => z.priorytet === "wysoki");
  const moje = imie ? pilne.filter((z) => z.tekst_md.indexOf(imie) >= 0) : [];
  const zrobione = (plan.zadania || {}).zrobione || 0, otwarte = (plan.zadania || {}).otwarte || 0;

  const pomysly = ((d.wyt || {}).pomysly || []).slice().sort((a, b) => (b.ocena_agenta || 0) - (a.ocena_agenta || 0));
  return {
    sprawy, dzialy, licz, naPodpis, nowosci, saNowe: nowe.length > 0, prace, pilne, moje, zrobione, otwarte, pomysly,
    nazwyEtapow: (d.wyt || {}).nazwy_etapow || {}, harm: harmonogram((d.harm || {}).tresc_md), mkt: d.mkt, ja: d.ja || {},
    obecni: ((d.obec || {}).panel || []), raportyOstatnie: poCzasie.slice(0, 8),
  };
}

// ---------------------------------------------------------------- klocki wyglądu
function obrecz(m) {
  const klocki = ["karol", "pawel", "razem", "raporty"].map((o) => new Array(m.licz[o] + 1).join('<i style="--k:' + KOLOR_OSOBY[o] + '"></i>')).join("");
  return '<div class="licznik-spraw"><div class="bloki-glowa"><div class="licz h">' + m.sprawy.length + "</div><span>" +
    odmiana(m.sprawy.length, "sprawa czeka", "sprawy czekają", "spraw czeka") + '</span></div><div class="bloki' + (m.sprawy.length > 40 ? " duzo" : "") + '" aria-hidden="true">' + klocki + "</div></div>";   // przy długiej kolejce klocki są mniejsze
}
function opisObreczy(m) {
  return '<ul class="obrecz-opis tylko-duzy">' + ["karol", "pawel", "razem", "raporty"].filter((o) => m.licz[o]).map((o) =>
    '<li style="--k:' + KOLOR_OSOBY[o] + '">' + NAZWA_OSOBY[o] + " " + m.licz[o] + "</li>").join("") + "</ul>";
}
function kadr(obraz, klasa, wnetrze, ikona, kolor) {
  return obraz ? '<figure class="kadr ' + (klasa || "") + '"><img src="' + e(obraz) + '" alt="" loading="lazy">' + (wnetrze || "") + "</figure>"
    : '<figure class="kadr brak ' + (klasa || "") + '" style="--k:' + (kolor || "var(--blekit)") + '">' + ik(ikona || "raport") + (wnetrze || "") + "</figure>";
}
function pipki(dz) {                                           // do pięciu spraw kropki, powyżej sama liczba
  return dz.sprawy.length > 5 ? '<b class="ile">' + dz.sprawy.length + "</b>" : '<div class="pipki">' + dz.sprawy.map(() => "<i></i>").join("") + "</div>";
}
function pracaKarta(p, duza) {
  const obraz = p.podglad ? plik("/api/prace/" + enc(p.id) + "/podglad") + (STATYCZNY ? "" : "?v=" + enc(p.podglad.czas || "")) : null;
  return '<div class="teraz ' + (duza ? "duze" : "") + '">' + kadr(obraz, "", "", "dzis", "var(--ok)") + '<div class="opis-t"><b>' + e(p.tytul) + "</b>" +
    (duza && p.etap ? '<span class="podpis">' + e(p.etap) + (p.nazwa ? " · " + e(p.nazwa) : "") + "</span>" : "") + '<div class="bieg-pracy"><i></i></div></div>' +
    (p.koniec_szacowany ? '<div class="eta">' + godzina(p.koniec_szacowany) + "<span>koniec</span></div>" : "") + "</div>";
}
function etykietaSprawy(s, m) {
  const dz = m.dzialy.filter((x) => x.n === s.dzial)[0], nr = dz.sprawy.indexOf(s) + 1;
  return (s.typ === "raport" ? "raport " : s.dzial.toLowerCase() + " ") + nr + " z " + dz.sprawy.length;
}
function kwestia(s) {
  if (s.typ === "raport") return s.pytanie ? s.tytul + ". " + s.pytanie : "Pokazuję Wam: " + s.tytul + ". Akceptujecie?";
  if (s.typ === "decyzja") return s.tytul + ". " + s.pytanie;
  return s.tytul;
}
function scenaKadr(s, m, duza) {
  const kolor = KOLOR_DZIALU[s.dzial] || "var(--fiolet)", plakat = '<span class="plakat lg">' + e(etykietaSprawy(s, m)) + "</span>";
  if (s.obraz) return '<figure class="kadr"><img src="' + e(s.obraz) + '" alt="">' + plakat + (duza ? "" : '<figcaption class="napis-agenta">' + e(skroc(kwestia(s), 120)) + "</figcaption>") + "</figure>";
  return '<figure class="kadr karta-pyt" style="--k:' + kolor + '">' + plakat + "<strong>" + e(duza ? s.tytul : skroc(s.tytul, 110)) + "</strong></figure>";
}
function gantt(h, duzy, ile) {
  const wiersze = h.wiersze.slice(0, ile || 99);
  const et = wiersze.map((w) => { const o = wlasciciel(w.kto); return '<span><i class="lit" style="--k:' + o.k + '">' + o.lit + "</i><em>" + e(w.n) + "</em></span>"; }).join("");
  const tory = wiersze.map((w) => {
    const o = wlasciciel(w.kto), l = h.poz(w.od.getTime()), p = h.poz(w.do.getTime() + DOBA);
    return '<div class="g-tor"><i class="g-pasek" style="left:' + l.toFixed(2) + "%;width:" + Math.max(1.5, p - l).toFixed(2) + "%;--k:" + o.k + '"><em>' + DNI[w.do.getDay()] + " " + w.do.getDate() + "." + (w.do.getMonth() + 1) + "</em></i></div>";
  }).join("");
  const prem = h.premOd ? '<div class="g-premiera" style="left:' + h.poz(h.premOd.getTime()).toFixed(2) + "%;right:" + (100 - h.poz(h.premDo.getTime() + DOBA)).toFixed(2) + '%"></div>' : "";
  const wPremierze = (t) => h.premOd && t >= h.premOd.getTime() && t <= h.premDo.getTime();
  return '<div class="gantt ' + (duzy ? "duzy" : "") + '"><div class="g-etykiety"><span></span>' + et + '</div><div class="g-pole"><div class="g-dni" style="grid-template-columns:repeat(' + h.dni.length + ',1fr)">' +
    h.dni.map((d) => '<span class="' + (wPremierze(d.t) ? "prem" : "") + '">' + d.napis + "</span>").join("") + "</div>" + prem + tory +
    '<div class="g-dzis" style="left:' + h.poz(Date.now()).toFixed(2) + '%"></div></div></div>';
}

// ---------------------------------------------------------------- kafle (plansza)
const zeZdjeciemNaPrzodzie = (lista) => lista.filter((n) => n.obraz).concat(lista.filter((n) => !n.obraz));   // duże pole mozaiki ma pokazać zdjęcie
const KAFLE = {
  dzis(m) {
    const d = new Date(), praca = m.prace[0];
    const prawa = (praca ? '<div class="modul"><span class="mono wersaliki">teraz się robi' + (m.prace.length > 1 ? " · " + m.prace.length : "") + "</span>" + pracaKarta(praca) + "</div>"
      : '<div class="modul"><span class="mono wersaliki">teraz się robi</span><p class="pusto">Żadna praca nie jest teraz zgłoszona.</p></div>') +
      '<div class="modul"><span class="mono wersaliki">' + (m.saNowe ? "nowe od Twojej wizyty" : "ostatnie raporty") + " · " + m.nowosci.length + '</span><div class="tasma-zdjec">' +
      zeZdjeciemNaPrzodzie(m.nowosci).map((n) => kadr(n.obraz, "", '<span class="plakat ld">' + n.g + "</span>")).join("") + "</div></div>" +
      '<div class="licznik-rzad"><div class="licz">' + m.pilne.length + "</div><span>pilnych zadań</span></div>";
    return glowaKafla("dzis", DNI[d.getDay()] + ". " + d.getDate() + " " + MIESIACE[d.getMonth()]) +
      '<div class="dzis-uklad"><div class="dzis-lewa">' + obrecz(m) + opisObreczy(m) + '</div><div class="dzis-prawa">' + prawa + "</div></div>";
  },
  sesja(m) {
    const s = m.sprawy[stan.sprawa] || m.sprawy[0];
    return glowaKafla("sesja") + '<div class="sesja-uklad prosty"><div class="sesja-prawa">' + kula() + '<div class="skrot"><div class="licz h">' + m.sprawy.length + '</div><p><b>' +
      odmiana(m.sprawy.length, "sprawa czeka", "sprawy czekają", "spraw czeka") + '</b></p></div><span class="guzik" data-przewodnik>' + (stan.przew.wylaczony ? "Otwórz sprawy" : ik("mik") + (stan.przew.dostepny ? "Rozmawiaj" : "Dołącz")) +
      '</span></div><div class="scena tylko-duzy">' + (s ? scenaKadr(s, m, false) : "") + "</div></div>";
  },
  wytwornia(m) {
    const grupa = (p) => (/prototyp|test|publiczna/.test(p.etap) ? "b" : p.etap === "ocena" ? "p" : "");
    const ile = {};
    m.pomysly.forEach((p) => { ile[p.etap] = (ile[p.etap] || 0) + 1; });
    const legenda = Object.keys(ile).sort((a, b) => ile[b] - ile[a]).slice(0, 3).map((et) =>
      '<li style="--k:' + (/prototyp|test|publiczna/.test(et) ? "var(--zloto)" : et === "ocena" ? "var(--limonka)" : "rgba(255,255,255,.22)") + '"><span><b>' + e(m.nazwyEtapow[et] || et) + ":</b> " + ile[et] + "</span></li>").join("");
    return glowaKafla("wytwornia") + '<div class="skrot"><div class="licz h">' + m.pomysly.length + '</div><p><b>' + odmiana(m.pomysly.length, "pomysł na grę", "pomysły na gry", "pomysłów na gry") +
      '</b><span class="tylko-duzy">nie tylko Blocky &amp; Crycket</span></p></div><div class="kropki" aria-hidden="true">' + m.pomysly.slice(0, 24).map((p) => '<i class="' + grupa(p) + '"></i>').join("") +
      '</div><ul class="legenda tylko-duzy">' + legenda + "</ul>";
  },
  plan(m) {
    const h = m.harm;
    if (!h) return glowaKafla("plan") + '<div class="skrot"><div class="licz h">' + m.zrobione + '</div><p><b>zadań zrobionych</b><span class="tylko-duzy">z ' + (m.zrobione + m.otwarte) + '</span></p></div><p class="pusto tylko-duzy">Harmonogram pojawi się, gdy w sejfie będzie notatka z terminami.</p>';
    const d = h.premOd, meta = d ? "premiera robocza " + d.getDate() + "." + (d.getMonth() + 1) : "";
    return glowaKafla("plan", meta) + (h.doPremiery != null ? '<div class="skrot"><div class="licz h">' + h.doPremiery + '</div><p><b>' + odmiana(h.doPremiery, "dzień do premiery", "dni do premiery", "dni do premiery") +
      '</b><span class="tylko-duzy">terminy to propozycja, zatwierdzicie je na sesji</span></p></div>' : "") + gantt(h, false, 5);
  },
  marketing(m) {
    const k = m.mkt || {}, n = k.najnowszy, czeka = k.czeka || 0, konta = (k.postiz || {}).konta;
    const obraz = n && n.miniatura ? plik(n.miniatura) : null;
    return glowaKafla("marketing") + '<div class="mkt"><div class="telefon">' + (obraz ? '<img src="' + e(obraz) + '" alt="">' : "") + '<span class="graj"></span>' + (n && n.ai ? '<span class="ai">AI</span>' : "") +
      (n && n.czas_s ? '<span class="czas">0:' + dwie(Math.round(n.czas_s)) + "</span>" : "") + '</div><div class="mkt-prawa"><div class="skrot"><div class="licz h">' + czeka + '</div><p><b>' +
      odmiana(czeka, "klip czeka", "klipy czekają", "klipów czeka") + '</b><span class="tylko-duzy">na akceptację</span></p></div>' + (n ? '<p class="podpis tylko-duzy">' + e(n.tytul || "") + "</p>" : "") +
      '<div class="zetony tylko-duzy"><span class="zeton ' + (konta && konta.tiktok ? "" : "pusty") + '">TikTok' + (konta && konta.tiktok ? "" : ": do podłączenia") + '</span><span class="zeton ' + (konta && konta.instagram ? "" : "pusty") + '">Instagram' +
      (konta && konta.instagram ? "" : ": do podłączenia") + "</span>" + (k.budzet ? '<span class="zeton">Higgsfield <b>' + String(k.budzet.zostalo).replace(".", ",") + " kr.</b></span>" : "") + "</div></div></div>";
  },
};
function odmiana(n, jeden, kilka, wiele) {
  if (n === 1) return jeden;
  const d = n % 10, s = n % 100;
  return d >= 2 && d <= 4 && (s < 12 || s > 14) ? kilka : wiele;
}
function glowaKafla(id, meta) {
  const p = POKOJE[id];
  return '<div class="glowa"><span class="znaczek">' + ik(p.ik) + "</span><h2>" + p.t + "</h2>" + (meta ? '<span class="meta">' + e(meta) + "</span>" : "") + "<kbd>" + (KOLEJ.indexOf(id) + 1) + "</kbd></div>";
}
function rysujPlansze() {
  plansza.innerHTML = KOLEJ.map((id) => '<section class="pokoj' + (id === stan.otwarty ? " cel" : "") + '" data-id="' + id + '" tabindex="0" role="button" aria-label="' + POKOJE[id].t + ' — otwórz">' + KAFLE[id](stan.m) + "</section>").join("");
}

// ---------------------------------------------------------------- pokoje (widok po przybliżeniu)
function glowaPokoju(id, tytul, opis, guzik) {
  const p = POKOJE[id];
  return '<div class="sz-glowa"><span class="okruszek">pokój ' + (KOLEJ.indexOf(id) + 1) + " z " + KOLEJ.length + '</span><span class="znaczek">' + ik(p.ik) + '</span><h1 tabindex="-1">' + tytul + "</h1>" + (guzik || "") + (opis ? "<p>" + opis + "</p>" : "") + "</div>";   // opis tylko, gdy niesie stan
}
const STARY = (widokStary) => "index.html#/" + widokStary;
const POKOJ = {
  dzis(m) {
    const d = new Date();
    return glowaPokoju("dzis", "Dziś, " + DNI_PELNE[d.getDay()] + " " + d.getDate() + " " + MIESIACE[d.getMonth()], "",
      '<button class="guzik" type="button" data-idz="sesja">' + ik("mik") + "Rozstrzygnij w Sesji</button>") +
      '<div class="dzis-duze">' + obrecz(m) + '<section class="blok"><h3>Czeka na Was <b>' + m.sprawy.length + '</b></h3><div class="obrazki">' +
      m.dzialy.map((dz) => { const zObrazem = dz.sprawy.filter((s) => s.obraz)[0]; return '<figure class="obrazek" style="--k:' + dz.k + '">' + kadr(zObrazem && zObrazem.obraz, "", "", dz.n === "Raporty" ? "raport" : "pytanie", dz.k) +
        '<figcaption><span class="jedno">' + e(dz.n) + "</span>" + pipki(dz) + "</figcaption></figure>"; }).join("") + "</div></section></div>" +
      '<section class="blok"><h3>' + (m.saNowe ? "Nowe od Twojej wizyty" : "Ostatnie raporty") + " <b>" + m.nowosci.length + '</b></h3><div class="obrazki">' +
      m.nowosci.map((n) => '<figure class="obrazek">' + kadr(n.obraz, "", '<span class="plakat ld">' + n.g + "</span>") + '<figcaption><span class="jedno">' + e(n.t) + "</span></figcaption></figure>").join("") + "</div></section>" +
      '<div class="kolumny dwie"><section class="blok"><h3>Teraz się robi <b>' + m.prace.length + "</b></h3>" + (m.prace.length ? m.prace.map((p) => pracaKarta(p, true)).join("") : '<p class="pusto">Żadna praca nie jest teraz zgłoszona.</p>') + "</section>" +
      '<section class="blok"><h3>Pilne zadania <b>' + m.pilne.length + '</b></h3><ul class="lista-pilne">' + (m.moje.length ? m.moje : m.pilne).slice(0, 5).map((z) => "<li>" + e(skroc(czysty(z.tekst_md), 150)) + "</li>").join("") +
      '</ul><a class="lacze" href="' + STARY("pytania") + '">Wszystkie zadania i pytania w dotychczasowym widoku</a></section></div>';
  },
  sesja(m) {                                                    // prosty ekran: kula, omawianie i bieżąca sprawa na dole
    if (stan.sprawa >= m.sprawy.length) stan.sprawa = 0;
    const s = m.sprawy[stan.sprawa], n = m.sprawy.length;
    const blokada = BEZ_ZAPISU ? ' disabled title="Podgląd tylko do czytania — decyzje w panelu na komputerze"' : "";
    let karta = '<div class="karta-sprawy pusta"><strong>Nic nie czeka na decyzję.</strong></div>';
    if (s) {
      const raport = s.typ === "raport", dec = s.typ === "decyzja";
      karta = '<div class="karta-sprawy" style="--k:' + (KOLOR_DZIALU[s.dzial] || "var(--fiolet)") + '">' +
        '<button type="button" class="strzalka" data-krok="-1" aria-label="Poprzednia sprawa">' + ik("wstecz") + "</button>" +
        miniatura(s) +
        '<div class="ks-tresc"><span class="mono wersaliki">' + (raport ? "raport" : dec ? "decyzja" : "pytanie") + " · " + (stan.sprawa + 1) + " z " + n + "</span><strong>" + e(s.tytul) + "</strong>" +
        ((raport || dec) && s.pytanie ? "<small>" + e(s.pytanie) + "</small>" : "") +
        '<textarea class="pole-odp niskie" id="odp-tekst" rows="1" placeholder="' + (raport ? "Co poprawić?" : dec ? "Dlaczego brak zgody? Możesz zostawić puste." : "Twoja odpowiedź") + '"' + (raport || dec ? " hidden" : "") + (BEZ_ZAPISU ? " disabled" : "") + "></textarea></div>" +
        '<div class="ks-akcje' + (dec ? " cztery" : "") + '">' + (raport ? '<button type="button" class="guzik" data-decyzja="zaakceptowane"' + blokada + '>Akceptuję</button><button type="button" class="guzik drugi" data-popraw' + blokada + ">Do poprawy</button>"
          : dec ? '<button type="button" class="guzik" data-potwierdz="zgoda"' + blokada + '>Zgoda</button><button type="button" class="guzik drugi" data-potwierdz="sprzeciw"' + blokada + ">Brak zgody</button>" +
            '<button type="button" class="guzik drugi" data-potwierdz="rozmowa"' + blokada + '>Do rozmowy</button><button type="button" class="guzik drugi" data-potwierdz="nieaktualna"' + blokada + ">Nieaktualna</button>"
          : '<button type="button" class="guzik" data-odpowiedz' + blokada + ">Zapisz</button>") + "</div>" +
        '<button type="button" class="strzalka p" data-krok="1" aria-label="Następna sprawa">' + ik("wstecz") + "</button></div>";
    }
    return '<div class="scena-przewodnika"><div class="sp-rozmowa" id="rozmowa">' + (wspolny.dostepny() ? trescWspolnej() : STATYCZNY ? "" : trescRozmowy()) + "</div>" +
      '<div class="sp-srodek">' + kula("wielka") + '<span class="sp-stan" id="sp-stan"></span><p class="sp-napis" id="sp-napis" aria-live="polite"></p><small class="sp-ty" id="sp-ty"></small>' +
      '<button class="guzik" type="button" data-prowadz' + (napisPrzyciskuAgenta() ? "" : " hidden") + ">" + ik("mik") + napisPrzyciskuAgenta() + "</button></div>" +
      '<div class="sp-dol"><div id="czeka"></div><div id="zdanie"></div>' + karta + '<details class="prywatnosc"><summary>Prywatność głosu</summary><p>' +
      (stan.przew.wylaczony ? "Przewodnik głosowy jest wyłączony. Rozmowa głosowa między Wami idzie bezpośrednio między przeglądarkami — panel jej nie nagrywa i nie wysyła do żadnej usługi mowy."
        : stan.przew.dostepny ? "Rozmowa z przewodnikiem idzie przez usługę ElevenLabs: trafia tam dźwięk z mikrofonu i treść rozmowy. Nie włączaj jej przy rozmowach o pieniądzach, umowach albo ludziach."
        : "Słuchanie na żywo to rozpoznawanie mowy przeglądarki: dźwięk trafia do jej producenta (Google albo Microsoft).") + "</p></details></div></div>";
  },
  wytwornia(m) {
    const kl = (p) => (/prototyp|test|publiczna/.test(p.etap) ? "b" : p.etap === "ocena" ? "p" : "");
    return glowaPokoju("wytwornia", "Wytwórnia", "",
      '<a class="guzik" href="' + STARY("wytwornia") + '">' + ik("plus") + "Otwórz Wytwórnię</a>") +
      '<div class="karty">' + m.pomysly.map((p) => '<a class="karta" style="text-decoration:none;color:inherit" href="' + STARY("wytwornia") + '"><span class="etap ' + kl(p) + '">' + e(m.nazwyEtapow[p.etap] || p.etap || "pomysł") +
        "</span><strong>" + e(p.nazwa) + "</strong>" + (p.zdanie ? '<span class="podpis">' + e(skroc(p.zdanie, 110)) + "</span>" : "") + (p.ocena_agenta != null ? '<span class="ocena">ocena agenta: ' + p.ocena_agenta + " / 30</span>" : "") + "</a>").join("") + "</div>";
  },
  plan(m) {
    const h = m.harm, razem = m.zrobione + m.otwarte;
    return glowaPokoju("plan", "Plan gry", h && h.premOd ? "" : "Postęp zadań. Harmonogram pojawi się, gdy w sejfie będzie notatka z terminami.") +
      (h ? gantt(h, true) + '<div class="g-opis mono"><span><i class="znak-teraz"></i>teraz</span><span><i class="znak-termin"></i>termin końca</span><span><i class="znak-prem"></i>okno premiery</span><span>P = Paweł · K = Karol · A = agent</span></div>' +
        '<div class="pole puste">Terminy to propozycja agenta — zatwierdzicie je na sesji.</div>' : "") +
      '<div class="kolumny dwie"><section class="blok"><h3>Zadania</h3><div class="duza">' + m.zrobione + " <span>z " + razem + ' zrobionych</span></div><div class="postep"><i style="width:' + (razem ? ((m.zrobione / razem) * 100).toFixed(1) : 0) + '%"></i></div>' +
      '<a class="lacze" href="' + STARY("pytania") + '">Zadania, decyzje i dziennik w dotychczasowym widoku</a></section>' +
      '<section class="blok"><h3>Pilne <b>' + m.pilne.length + '</b></h3><ul class="lista-pilne">' + m.pilne.slice(0, 5).map((z) => "<li>" + e(skroc(czysty(z.tekst_md), 150)) + "</li>").join("") + "</ul></section></div>";
  },
  marketing(m) {
    const k = m.mkt || {}, n = k.najnowszy, obraz = n && n.miniatura ? plik(n.miniatura) : null;
    return glowaPokoju("marketing", "Marketing", "", '<a class="guzik" href="' + STARY("marketing") + '">' + ik("klip") + "Otwórz studio klipów</a>") +
      '<div class="kolumny dwie"><section class="blok"><h3>Czeka na akceptację <b>' + (k.czeka || 0) + "</b></h3>" + (n ? '<div class="wiersz" style="align-items:flex-start;gap:22px;flex-wrap:nowrap"><div class="telefon duzy">' + (obraz ? '<img src="' + e(obraz) + '" alt="">' : "") +
        '<span class="graj"></span></div><div class="blok"><div class="tresc"><strong>' + e(n.tytul || "") + "</strong><small>" + e(n.stan_opis || "") + "</small></div></div></div>" : '<p class="pusto">Żaden klip nie czeka.</p>') + "</section>" +
      '<div class="blok" style="gap:26px"><section class="blok"><h3>Konta</h3><div class="pole puste">' + ((k.postiz || {}).konta ? "Konta są podłączone." : "TikTok i Instagram nie są jeszcze podłączone. Do tego czasu klipy wgrywacie ręcznie z paczki.") + "</div></section>" +
      (k.budzet ? '<section class="blok"><h3>Budżet tygodnia</h3><div class="duza">' + String(k.budzet.zostalo).replace(".", ",") + " <span>z " + k.budzet.limit + " kr. zostało</span></div></section>" : "") + "</div></div>";
  },
};

// ---------------------------------------------------------------- kamera i nawigacja
function pokoj(id) { return plansza.querySelector('[data-id="' + id + '"]'); }
function ustawHash(id) { try { if (location.hash.slice(1) !== id) location.hash = id; } catch (err) { /* nic */ } }
function sasiedni(id, krok) { const i = KOLEJ.indexOf(id); return KOLEJ[(i + krok + KOLEJ.length) % KOLEJ.length]; }
function odswiezNawigacje() {
  document.body.dataset.pokoj = stan.otwarty || "";
  mapka.querySelectorAll("button").forEach((b) => b.setAttribute("aria-current", stan.otwarty ? String(b.dataset.do === stan.otwarty) : "false"));
  if (!stan.otwarty) return;
  [[sasiadL, -1], [sasiadP, 1]].forEach(([b, krok]) => { const id = sasiedni(stan.otwarty, krok); b.dataset.do = id; b.querySelector("span").textContent = POKOJE[id].t; b.setAttribute("aria-label", "Przejdź: " + POKOJE[id].t); });
}
function celuj(id) {
  const k = pokoj(id), v = widok.getBoundingClientRect();
  const s = Math.max(v.width / k.offsetWidth, v.height / k.offsetHeight);
  plansza.style.transform = "translate(" + (v.width / 2 - (k.offsetLeft + k.offsetWidth / 2) * s) + "px," + (v.height / 2 - (k.offsetTop + k.offsetHeight / 2) * s + przewijak.scrollTop) + "px) scale(" + s + ")";
}
function celujOdRazu(id) { plansza.style.transition = "none"; celuj(id); void plansza.offsetWidth; plansza.style.transition = ""; }
function pokaz(id, bezFokusu) {
  const przewiniecie = bezFokusu ? szczegol.scrollTop : 0;
  szczegol.style.setProperty("--h", POKOJE[id].h);
  szczegol.innerHTML = '<div class="sz">' + POKOJ[id](stan.m) + "</div>";
  szczegol.hidden = false;
  szczegol.scrollTop = przewiniecie;
  requestAnimationFrame(() => szczegol.classList.add("widac"));
  const h = szczegol.querySelector("h1");
  if (h && !bezFokusu) h.focus({ preventScroll: true });
  document.body.classList.remove("obraz-duzy");
  odswiezAgenta();
  rysujDok();
}
function otworz(id, odRazu) {
  if (!POKOJE[id] || stan.otwarty === id || !stan.m) return;
  const bylo = stan.otwarty, moje = ++stan.licznik, plynnie = CZAS && !odRazu;
  stan.otwarty = id;
  document.body.classList.add("w-pokoju");
  plansza.classList.add("lot");
  plansza.querySelectorAll(".pokoj").forEach((x) => x.classList.toggle("cel", x.dataset.id === id));
  odswiezNawigacje();
  ustawHash(id);
  if (!plynnie) { celujOdRazu(id); pokaz(id); return; }
  szczegol.classList.remove("widac");
  setTimeout(() => {
    if (moje !== stan.licznik) return;
    szczegol.hidden = true;
    celuj(id);
    setTimeout(() => { if (moje === stan.licznik) pokaz(id); }, CZAS - 90);
  }, bylo ? 140 : 0);
}
function zamknij() {
  if (!stan.otwarty) return;
  const id = stan.otwarty, moje = ++stan.licznik;
  stan.otwarty = null;
  szczegol.classList.remove("widac");
  odswiezNawigacje();
  ustawHash("");
  setTimeout(() => {
    if (moje !== stan.licznik) return;
    szczegol.hidden = true;
    document.body.classList.remove("w-pokoju");
    plansza.classList.remove("lot");
    plansza.style.transform = "";
    const k = pokoj(id);
    if (k) k.focus({ preventScroll: true });
  }, CZAS ? 150 : 0);
}
function ustawSprawe(i) {
  const n = stan.m.sprawy.length;
  if (!n) return;
  stan.sprawa = ((i % n) + n) % n;
  if (stan.otwarty === "sesja") pokaz("sesja", true);
}
async function decyzja(wartosc, komentarz, cel) {             // cel: sprawa, której dotyczy zapis (domyślnie ta na ekranie)
  const s = cel || stan.m.sprawy[stan.sprawa];
  if (!s || s.typ !== "raport" || BEZ_ZAPISU) return;
  const cialo = { wartosc: wartosc }, naEkranie = (stan.m.sprawy[stan.sprawa] || {}).id;
  komentarz = String(komentarz || (wartosc === "do_poprawy" && !cel ? ($("odp-tekst") || {}).value || "" : "")).trim();
  if (komentarz) cialo.komentarz = komentarz;
  try {
    if (window.BC_CHMURA === true) { await chmura("/api/raporty/" + enc(s.id) + "/decyzja", cialo); stan.nakladka.raporty[s.id] = true; }
    else await api("/api/raporty/" + enc(s.id) + "/decyzja", { metoda: "POST", cialo: cialo });
    grzanka(wartosc === "zaakceptowane" ? "Zaakceptowane: " + s.tytul : "Do poprawy: " + s.tytul);
    await odswiez(true);
    zostanNa(naEkranie === s.id ? null : naEkranie);
    poZapisie((wartosc === "zaakceptowane" ? "akceptacja" : "do poprawy") + ", raport „" + skroc(s.tytul, 80) + "”");
    wyslijScene({ zapisano: true, sprawa: (stan.m.sprawy[stan.sprawa] || {}).id || "" });
    zapowiedz();
  } catch (err) { grzanka(err.message || "Nie udało się zapisać decyzji.", true); }
}
const NAPIS_POTWIERDZENIA = { zgoda: "Zgoda", sprzeciw: "Brak zgody", rozmowa: "Do rozmowy na sesji", nieaktualna: "Nieaktualna" };
async function potwierdzDecyzje(akcja, powod, cel) {          // odpowiedź drugiej osoby na decyzję z jednym podpisem (D-043) albo oznaczenie jej jako nieaktualnej
  const s = cel || stan.m.sprawy[stan.sprawa], naEkranie = (stan.m.sprawy[stan.sprawa] || {}).id;
  if (!s || s.typ !== "decyzja" || BEZ_ZAPISU || !NAPIS_POTWIERDZENIA[akcja]) return;
  const nieakt = akcja === "nieaktualna", sciezka = "/api/sejf/decyzje/" + enc(s.id) + (nieakt ? "/status" : "/potwierdzenie");
  const cialo = nieakt ? { status: "nieaktualna" } : { odpowiedz: akcja };
  powod = String(powod || "").trim();
  if (powod && akcja === "sprzeciw") cialo.uzasadnienie = powod.slice(0, 900);
  try {
    if (window.BC_CHMURA === true) { cialo.wobec = s.wobec; await chmura(sciezka, cialo); stan.nakladka.decyzje[s.id] = true; }
    else { cialo.wersja = ((stan.d.plan || {}).wersje || {}).decyzje; await api(sciezka, { metoda: "POST", cialo: cialo }); }
    grzanka(NAPIS_POTWIERDZENIA[akcja] + ": " + skroc(s.tytul, 70));
    await odswiez(true);
    zostanNa(naEkranie === s.id ? null : naEkranie);
    poZapisie(NAPIS_POTWIERDZENIA[akcja].toLowerCase() + ", decyzja „" + skroc(s.tytul, 80) + "”");
    wyslijScene({ zapisano: true, sprawa: (stan.m.sprawy[stan.sprawa] || {}).id || "" });
    zapowiedz();
  } catch (err) {
    grzanka(err.status === 409 ? "Rejestr decyzji zmienił się w międzyczasie — odświeżam, spróbuj jeszcze raz." : err.message || "Nie udało się zapisać.", true);
    if (err.status === 409) odswiez(true);
  }
}
async function zapiszUstalenie(tytul, tresc) {                // ustalenie z rozmowy jako nowa decyzja ✅ z podpisem tej osoby (D-246, D-248)
  if (BEZ_ZAPISU) return;
  const gra = stan.gra !== "wszystkie" ? stan.gra : "";
  try {
    if (window.BC_CHMURA === true) await chmura("/api/sejf/decyzje/nowa", { tytul: tytul, tresc: tresc, gra: gra });
    else await api("/api/sejf/decyzje/nowa", { metoda: "POST", cialo: { tytul: tytul, tresc: tresc, gra: gra || null, wersja: ((stan.d.plan || {}).wersje || {}).decyzje } });
    grzanka("Ustalenie zapisane: " + skroc(tytul, 70));
    await odswiez(true);
    if (przewodnik.aktywny()) przewodnik.kontekst("Zapis wykonany: ustalenie „" + skroc(tytul, 80) + "” jest w Rejestrze decyzji. Wracamy do sprawy na ekranie.");
  } catch (err) {
    grzanka(err.status === 409 && (err.dane || {}).kod !== "juz_zapisane" ? "Rejestr decyzji zmienił się w międzyczasie — odświeżam, powiedz ustalenie jeszcze raz." : err.message || "Nie udało się zapisać ustalenia.", true);
    if (err.status === 409) odswiez(true);
  }
}
async function zapiszOdpowiedz(tekst, cel) {
  const s = cel || stan.m.sprawy[stan.sprawa], naEkranie = (stan.m.sprawy[stan.sprawa] || {}).id;
  tekst = String(tekst || "").trim();
  if (!s || s.typ !== "pytanie" || BEZ_ZAPISU) return;
  if (tekst.length < 2) { grzanka("Odpowiedź jest pusta.", true); return; }
  try {
    if (window.BC_CHMURA === true) { await chmura("/api/sejf/pytania/" + enc(s.nr) + "/odpowiedz", { tekst: tekst }); stan.nakladka.pytania[s.nr] = true; }
    else await api("/api/sejf/pytania/" + enc(s.nr) + "/odpowiedz", { metoda: "POST", cialo: { tekst: tekst, wersja: ((stan.d.plan || {}).wersje || {}).pytania } });
    grzanka("Odpowiedź zapisana: " + skroc(s.tytul, 60));
    const pole = $("odp-tekst");
    if (pole && !cel) pole.value = "";
    await odswiez(true);
    zostanNa(naEkranie === s.id ? null : naEkranie);
    poZapisie("odpowiedź na pytanie „" + skroc(s.tytul, 80) + "”");
    wyslijScene({ zapisano: true, sprawa: (stan.m.sprawy[stan.sprawa] || {}).id || "" });
    zapowiedz();
  } catch (err) {
    grzanka(err.status === 409 ? "Lista pytań zmieniła się w międzyczasie — odświeżam, spróbuj jeszcze raz." : err.message || "Nie udało się zapisać odpowiedzi.", true);
    if (err.status === 409) odswiez(true);
  }
}

// ---------------------------------------------------------------- rozmowa głosowa (ten sam pokój rozmów co w dotychczasowym widoku)
const OPIS_W_ROZMOWIE = { mowi: "mówi", wyciszony: "wyciszony", bez_mikrofonu: "bez mikrofonu", polaczony: "w rozmowie", laczenie: "łączy się" };
function trescRozmowy() {
  const r = stan.rozmowa, wRozmowie = !!(r && r.dolaczony);
  const osoby = wRozmowie && stan.pokoj ? (stan.pokoj.pokoj || {}).uczestnicy || [] : (((stan.d || {}).obec || {}).rozmowa || {}).osoby || [];
  const lista = osoby.length ? '<div class="zetony">' + osoby.map((o) => '<span class="zeton' + (o.stan === "mowi" ? " mowi" : "") + '">' + e(String(o.kto || "?").split(" ")[0]) +
    " <b>" + (OPIS_W_ROZMOWIE[o.stan] || "") + "</b></span>").join("") + "</div>" : '<span class="podpis">Nikogo nie ma jeszcze w rozmowie.</span>';
  if (!wRozmowie) {
    const m = mozliwosci();
    return lista + '<div class="wiersz"><button type="button" class="guzik maly" data-rozmowa="dolacz"' + (m.rtc ? "" : " disabled") + ">" + ik("mik") + "Dołącz do rozmowy</button></div>" +
      (m.powod ? '<span class="podpis">' + e(m.powod) + "</span>" : "");
  }
  return lista + '<div class="wiersz"><button type="button" class="guzik drugi maly" data-rozmowa="wycisz">' + (r.wyciszony ? "Włącz mikrofon" : "Wycisz") +
    '</button><button type="button" class="guzik drugi maly" data-rozmowa="rozlacz">Rozłącz</button></div>' + (r.mikrofonBlad ? '<span class="podpis">' + e(r.mikrofonBlad) + "</span>" : "");
}
function panelRozmowy() {
  return STATYCZNY ? "" : '<section class="blok"><h3>Rozmowa</h3><div class="pole" id="rozmowa">' + trescRozmowy() + "</div></section>";
}
function odswiezRozmowe() { const k = $("rozmowa"); if (k) k.innerHTML = wspolny.dostepny() ? trescWspolnej() : trescRozmowy(); }
async function rozmowaAkcja(co) {
  try {
    if (co === "dolacz") {
      if (!stan.rozmowa) stan.rozmowa = new Rozmowa({ api: api, naStan: (st) => { stan.pokoj = st; odswiezRozmowe(); }, naKomunikat: (t, typ) => grzanka(t, typ === "blad") });
      await stan.rozmowa.dolacz();
    } else if (co === "wycisz" && stan.rozmowa) stan.rozmowa.wycisz(!stan.rozmowa.wyciszony);
    else if (co === "rozlacz" && stan.rozmowa) await stan.rozmowa.rozlacz();
  } catch (err) { grzanka(err.message || "Nie udało się połączyć rozmowy.", true); }
  odswiezRozmowe();
}

// ---------------------------------------------------------------- agent prowadzi: mówi, słucha, zapisuje po 5 sekundach
// Głos agenta: neuronowe głosy Microsoftu z serwera panelu (jak w Saga Studio), głos przeglądarki albo cisza.
function wyborGlosu() {
  const g = stan.glosy, opcje = [["wyl", "wyłączony (agent pisze, nie mówi)"]]
    .concat(g && g.dostepna ? g.glosy.map((x) => [x.id, x.nazwa]) : []).concat(maMowe() ? [["przegladarka", "głos przeglądarki (słaby)"]] : []);
  return '<div class="wiersz"><label class="podpis" for="glos-wybor">Głos agenta</label><select id="glos-wybor" class="wybor">' +
    opcje.map((o) => '<option value="' + o[0] + '"' + (o[0] === stan.glos ? " selected" : "") + ">" + e(o[1]) + "</option>").join("") +
    '</select><button type="button" class="guzik drugi maly" data-proba-glosu>Posłuchaj</button></div>';
}
const nagrania = new Map();                                     // "głos|zdanie" -> Promise<Blob> (pobrane albo w drodze)
function pobierzMowe(zdanie) {
  const klucz = stan.glos + "|" + zdanie;
  if (!nagrania.has(klucz)) {
    if (nagrania.size > 60) nagrania.delete(nagrania.keys().next().value);
    const kto = (() => { try { return localStorage.getItem("bc.kto") || ""; } catch (err) { return ""; } })();
    const naglowki = { "X-BC": "1", "Content-Type": "application/json" };
    if (kto) naglowki["X-BC-Kto"] = encodeURIComponent(kto);
    const obietnica = fetch("/api/sesje/mowa", { method: "POST", headers: naglowki, credentials: "same-origin", cache: "no-store",
      body: JSON.stringify({ tekst: zdanie.slice(0, 590), glos: stan.glos }) }).then((r) => { if (!r.ok) throw new Error("głos " + r.status); return r.blob(); });
    obietnica.catch(() => nagrania.delete(klucz));
    nagrania.set(klucz, obietnica);
  }
  return nagrania.get(klucz);
}
/** Zaczyna pobierać głos dla wypowiedzi, zanim agent zacznie ją mówić (np. następna sprawa w kolejce). */
function przygotujMowe(tekst) {
  if (!stan.prowadzi || !stan.glos || stan.glos === "wyl" || stan.glos === "przegladarka") return;
  podzielNaZdania(tekst).forEach((z) => { pobierzMowe(z).catch(() => {}); });
}
async function mowaSerwera(zdanie) {
  try {
    return await odtworz(await pobierzMowe(zdanie));
  } catch (err) {
    if (!stan.glosBlad) { stan.glosBlad = true; grzanka("Głos agenta z serwera nie odpowiada — agent pisze dalej bez głosu.", true); }
    return false;
  }
}
function ustawGlos(id, bezZapisu) {
  const serwerowe = stan.glosy && stan.glosy.dostepna ? stan.glosy.glosy.map((x) => x.id) : [];
  stan.glos = id === "przegladarka" || id === "wyl" || serwerowe.indexOf(id) >= 0 ? id : serwerowe.length ? "marek" : "wyl";
  stan.glosBlad = false;
  ustawSilnikMowy(stan.glos === "przegladarka" ? null : stan.glos === "wyl" ? () => Promise.resolve(false) : mowaSerwera);
  if (!bezZapisu) { try { localStorage.setItem("bc.v2.glos", stan.glos); } catch (err) { /* nic */ } }
}
async function wczytajGlosy() {
  stan.glosy = STATYCZNY ? null : await pobierz("/api/sesje/mowa");
  let zapamietany = "";
  try { zapamietany = localStorage.getItem("bc.v2.glos") || ""; } catch (err) { /* nic */ }
  ustawGlos(zapamietany, true);
  if (stan.otwarty === "sesja") pokaz("sesja", true);
}
function idzDo(id) {                                            // agent (albo komenda głosem) pokazuje pokój obu osobom
  if (id) otworz(id); else zamknij();
  wyslijScene({ pokoj: id || "" });
}

function panelAgenta() {
  if (stan.przew.dostepny) return panelPrzewodnika();
  const opis = !stan.prowadzi ? "Agent czeka. Włącz prowadzenie, a zacznie mówić i słuchać."
    : stan.sluchStan === "brak_zgody" ? "Brak zgody na mikrofon — agent mówi, ale Was nie słyszy. Decyzje klikacie."
    : !maSluch() ? "Ta przeglądarka nie rozpoznaje mowy — agent mówi, decyzje klikacie. Słuchanie działa w Chrome i Edge."
    : "Agent mówi i słucha.";
  return '<section class="blok"><h3>Agent</h3><div class="pole"><span class="podpis">' + e(opis) + "</span>" + wyborGlosu() + '<div id="napisy" class="napisy"></div><div id="czeka"></div><div id="zdanie"></div>' +
    '<details class="prywatnosc"><summary>Prywatność głosu</summary><p>Słuchanie na żywo to rozpoznawanie mowy przeglądarki: dźwięk trafia do jej producenta (Google albo Microsoft).' +
    (stan.glosy && stan.glosy.dostepna ? " Głosy Microsoftu: tekst wypowiedzi agenta trafia do usługi Microsoftu." : "") + "</p></details></div></section>";
}
function odswiezAgenta() {
  const n = $("napisy"), c = $("czeka"), ja = (stan.m && stan.m.ja.kto) || "Ty";
  if (n) n.innerHTML = stan.napisy.slice(-3).map((x) => '<div class="kwestia"><i class="awatar">' + e(inicjal(ja)) + "</i><span>" + (x.koncowy ? "<b>" + e(x.tekst) + "</b>" : e(x.tekst)) + "</span></div>").join("");
  if (c) c.innerHTML = stan.czeka ? '<div class="wykryto"><span class="mono wersaliki" style="color:var(--ok)">usłyszałem</span><strong>' + e(stan.czeka.opis) + "</strong><small>Zapisuję za " + stan.czeka.zostalo +
    " s z podpisem: " + e(ja) + '.</small><div class="wiersz"><button type="button" class="guzik drugi maly" data-cofnij>Cofnij</button></div></div>'
    : stan.scena.obce ? '<div class="wykryto"><span class="mono wersaliki" style="color:var(--ok)">' + e(stan.scena.obce.kto) + " zapisuje</span><strong>" + e(stan.scena.obce.opis) +
      "</strong><small>Zapis za " + stan.scena.obce.zostalo + " s — cofnąć może tylko ta osoba.</small></div>" : "";
  const zd = $("zdanie"), biezaca = stan.m && stan.m.sprawy[stan.sprawa], z = stan.zdanie;
  if (zd) zd.innerHTML = !(z && biezaca && z.sprawa === biezaca.id) ? ""
    : z.stan === "trwa" ? '<p class="podpis">Agent myśli nad odpowiedzią…</p>'
    : z.stan === "gotowe" ? '<div class="zdanie-agenta"><span class="mono wersaliki">zdanie agenta</span><p>' + e(z.tekst) + "</p></div>"
    : z.stan === "blad" ? '<p class="podpis">Agent nie odpowiedział: ' + e(z.blad || "") + "</p>" : "";
}
async function poprosOZdanie() {
  const s = stan.m.sprawy[stan.sprawa];
  if (!s || STATYCZNY) return;
  try {
    const z = await api("/api/sesje/zdanie", { metoda: "POST", czas: 20000,
      cialo: { sprawa: s.id, rodzaj: s.typ, tytul: skroc(s.tytul, 290), opis: skroc((s.pytanie ? s.pytanie + "\n" : "") + s.opis, 2900) } });
    stan.zdanie = z;
    stan.zdanieCzekam = s.id;
    odswiezAgenta();
    if (stan.prowadzi) mow("Chwila, myślę.");
  } catch (err) {
    grzanka(err.status === 404 ? "Zdanie agenta zadziała po ponownym uruchomieniu panelu." : err.message || "Agent jest teraz niedostępny.", true);
  }
}

// ---------------------------------------------------------------- wspólna scena: ta sama sprawa i odliczanie u obu osób
async function wyslijScene(zmiana) {
  wspolny.pokazInnym(zmiana);                                      // wspólny pokój: druga osoba widzi to samo
  if (STATYCZNY || stan.scena.jest === false) return;
  try {
    const s = await api("/api/sesje/scena", { metoda: "POST", cialo: zmiana, czas: 8000 });
    stan.scena.jest = true;
    stan.scena.moja = stan.scena.wersja = s.wersja;
    stan.scena.zapisy = s.zapisy;
  } catch (err) { if (err.status === 404) stan.scena.jest = false; }   // starszy serwer: bez wspólnej sceny
}
async function sprawdzScene() {
  if (STATYCZNY || stan.scena.jest === false || (stan.otwarty !== "sesja" && !stan.prowadzi) || document.hidden || !stan.m) return;
  let s;
  try { s = await api("/api/sesje/scena", { czas: 8000 }); } catch (err) { if (err.status === 404) stan.scena.jest = false; return; }
  stan.scena.jest = true;
  if (s.zdanie && JSON.stringify(s.zdanie) !== JSON.stringify(stan.zdanie)) {
    stan.zdanie = s.zdanie;
    if (s.zdanie.stan === "trwa") stan.zdanieCzekam = s.zdanie.sprawa;   // druga osoba też usłyszy odpowiedź
    const biezaca = stan.m.sprawy[stan.sprawa];
    if (s.zdanie.stan !== "trwa" && stan.zdanieCzekam === s.zdanie.sprawa) {
      stan.zdanieCzekam = null;
      if (s.zdanie.stan === "gotowe" && stan.prowadzi && biezaca && biezaca.id === s.zdanie.sprawa) mow(s.zdanie.tekst);
    }
    odswiezAgenta();
  }
  const obce = s.czeka && !stan.czeka ? s.czeka : null;
  const zmianaObcej = JSON.stringify(obce) !== JSON.stringify(stan.scena.obce);
  stan.scena.obce = obce;
  if (s.wersja !== stan.scena.wersja) {
    const pierwszyOdczyt = stan.scena.zapisy === null, bylyZapisy = stan.scena.zapisy;
    stan.scena.wersja = s.wersja;
    stan.scena.zapisy = s.zapisy;
    if (!pierwszyOdczyt && s.zapisy !== bylyZapisy) await odswiez(true);   // druga osoba coś zapisała — bierzemy świeże dane
    if (s.wersja !== stan.scena.moja && s.sprawa) {
      const i = stan.m.sprawy.findIndex((x) => x.id === s.sprawa);
      const pisane = $("odp-tekst");
      if (i >= 0 && i !== stan.sprawa && !(pisane && pisane.value)) { stan.sprawa = i; if (stan.otwarty === "sesja") pokaz("sesja", true); zapowiedz(); return; }
    }
  }
  if (typeof s.pokoj === "string") {                           // agent drugiej osoby pokazał inny pokój — idziemy za nim
    const znany = stan.scena.pokoj;
    stan.scena.pokoj = s.pokoj;
    if (znany !== undefined && s.pokoj !== znany && s.wersja !== stan.scena.moja && (stan.otwarty || "") !== s.pokoj) { if (s.pokoj) otworz(s.pokoj); else zamknij(); }
  }
  if (zmianaObcej) odswiezAgenta();
}
function zapowiedz() {
  if (!stan.prowadzi) return;
  const s = stan.m.sprawy[stan.sprawa];
  if (!s) { mow("To wszystko. Tyle mi wystarczy, dziękuję."); prowadz(false); return; }
  const wstep = s.dzial !== stan.dzialMowiony ? "Dział: " + s.dzial + ". " : "";
  stan.dzialMowiony = s.dzial;
  const wypowiedz = wstep + kwestia(s), nastepna = stan.m.sprawy[stan.sprawa + 1];
  przygotujMowe(wypowiedz);
  mow(wypowiedz);
  if (nastepna) przygotujMowe((nastepna.dzial !== s.dzial ? "Dział: " + nastepna.dzial + ". " : "") + kwestia(nastepna));
}
function krok(n) { ustawSprawe(stan.sprawa + n); wyslijScene({ sprawa: (stan.m.sprawy[stan.sprawa] || {}).id || "" }); zapowiedz(); }
function cofnij(glosem) {
  if (!stan.czeka) return;
  clearInterval(stan.czeka.zegar);
  stan.czeka = null;
  odswiezAgenta();
  wyslijScene({ czeka: null });
  if (glosem || stan.prowadzi) mow("Cofnięte.");
}
function zaplanuj(opis, wykonaj) {
  if (BEZ_ZAPISU) { mow("W podglądzie tylko do czytania nie zapisuję decyzji."); return; }
  if (stan.czeka) { const poprzedni = stan.czeka; clearInterval(poprzedni.zegar); stan.czeka = null; poprzedni.wykonaj(); }   // kolejna decyzja potwierdza poprzednią — żaden zapis nie przepada
  const c = { opis: opis, zostalo: 6, zegar: 0, wykonaj: wykonaj };
  c.zegar = setInterval(() => {
    c.zostalo -= 1;
    if (c.zostalo > 0) { odswiezAgenta(); return; }
    clearInterval(c.zegar);
    if (stan.czeka === c) { stan.czeka = null; odswiezAgenta(); wykonaj(); }
  }, 1000);
  stan.czeka = c;
  odswiezAgenta();
  wyslijScene({ czeka: { opis: opis, sekundy: c.zostalo } });
  mow("Zapisuję.");                                            // krótko: w trakcie mowy agent nie słucha, a „cofnij” ma zdążyć paść
}
function komenda(k) {
  const s = stan.m.sprawy[stan.sprawa];
  if (k.typ === "cofnij") { cofnij(true); return; }
  if (k.typ === "pokoj") { idzDo(k.reszta); return; }
  if (k.typ === "calosc") { idzDo(""); return; }
  if (k.typ === "stop") { prowadz(false); return; }
  if (k.typ === "dalej") { krok(1); return; }
  if (k.typ === "wstecz") { krok(-1); return; }
  if (!s) return;
  if (stan.scena.obce && /^(akceptuj|popraw|odpowiedz)$/.test(k.typ)) return;   // druga osoba już to odlicza — nie dublujemy podpisu
  if (s.typ === "raport" && k.typ === "akceptuj") zaplanuj("„Akceptujemy” — " + skroc(s.tytul, 70), () => decyzja("zaakceptowane", "", s));
  else if (s.typ === "raport" && k.typ === "popraw") zaplanuj("„Do poprawy” — " + skroc(s.tytul, 70) + (k.reszta ? ": " + skroc(k.reszta, 120) : ""), () => decyzja("do_poprawy", k.reszta, s));
  else if (s.typ === "pytanie" && k.typ === "odpowiedz") zaplanuj("Odpowiedź: „" + skroc(k.reszta, 160) + "”", () => zapiszOdpowiedz(k.reszta, s));
  else if (s.typ === "decyzja" && k.typ === "akceptuj") zaplanuj("„Zgoda” — " + skroc(s.tytul, 70), () => potwierdzDecyzje("zgoda", "", s));
  else if (s.typ === "pytanie" && k.typ === "akceptuj") mow("To pytanie otwarte. Powiedz: odpowiedź, a potem jej treść.");
  else if (k.typ === "zdanie") poprosOZdanie();
}
function naMowe(z) {
  const ost = stan.napisy[stan.napisy.length - 1];
  if (ost && !ost.koncowy) stan.napisy[stan.napisy.length - 1] = z; else stan.napisy.push(z);
  if (stan.napisy.length > 12) stan.napisy.splice(0, stan.napisy.length - 12);
  if (z.koncowy && stan.prowadzi) { const k = rozpoznajKomende(z.tekst); if (k) komenda(k); }
  odswiezAgenta();
}
function prowadz(wlacz) {
  stan.prowadzi = !!wlacz;
  if (stan.prowadzi) {
    if (!stan.sluch) stan.sluch = new Sluch(naMowe, (s) => { stan.sluchStan = s; if (s === "brak_zgody" && stan.otwarty === "sesja") pokaz("sesja", true); });
    stan.sluchStan = "";
    stan.sluch.start();
    stan.dzialMowiony = null;
    const razem = stan.m.sprawy.length, rap = stan.m.licz.raporty, ileDec = stan.m.licz.decyzje || 0;
    const wstep = "Cześć. " + odmiana(razem, "Czeka jedna sprawa", "Czekają " + razem + " sprawy", "Czeka " + razem + " spraw") + ": raporty " + rap + ", pytania " + (razem - rap - ileDec) + (ileDec ? ", decyzje do potwierdzenia " + ileDec : "") + ". Zaczynam.";
    if (stan.glos !== "przegladarka" || maMowe()) {
      przygotujMowe(wstep);
      mow(wstep).then((doKonca) => { if (doKonca) zapowiedz(); });
    } else zapowiedz();
  } else {
    ucisz();
    if (stan.sluch) stan.sluch.stop();
    if (stan.czeka) { clearInterval(stan.czeka.zegar); stan.czeka = null; }
  }
  $("agent-pasek").hidden = !stan.prowadzi;
  if (stan.otwarty === "sesja") pokaz("sesja", true);
}
window.bcSymulujMowe = (tekst) => naMowe({ tekst: String(tekst), koncowy: true });   // do prób bez mikrofonu (konsola przeglądarki)

// ---------------------------------------------------------------- przewodnik głosowy (ElevenLabs): prowadzi po całym panelu
// Agent mówi i słucha w usłudze ElevenLabs, a ekranem steruje narzędziami poniżej. Zapis decyzji zawsze przechodzi
// przez kartę odliczania (zaplanuj) i dostaje podpis osoby przy tej przeglądarce — agent niczego nie podpisuje.
const CHMURA = window.BC_CHMURA === true;                        // podgląd w chmurze: mały serwer zna osobę (ciasteczko) i wydaje adres rozmowy
const ktoWChmurze = () => { try { return decodeURIComponent((document.cookie.match(/(?:^|; )bc_kto=([^;]*)/) || [])[1] || ""); } catch (err) { return ""; } };
async function chmura(sciezka, cialo) {                         // cialo: brak = GET, true = POST bez treści, obiekt = POST z JSON
  const zTrescia = cialo && cialo !== true;
  const r = await fetch(sciezka, { method: cialo === undefined ? "GET" : "POST", cache: "no-store", credentials: "same-origin",
    headers: zTrescia ? { "Content-Type": "application/json" } : undefined, body: zTrescia ? JSON.stringify(cialo) : undefined });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.blad || "Serwer panelu w chmurze odpowiedział błędem " + r.status + ".");
  return d;
}
const ja = () => (CHMURA && ktoWChmurze()) || (stan.m && stan.m.ja && stan.m.ja.kto) || "Ty";
const dzienSlowami = (d) => DNI_PELNE[d.getDay()] + " " + d.getDate() + " " + MIESIACE[d.getMonth()];
function trescMedium(s) {                                       // bieżący obraz albo film sprawy (film, jeśli jest, idzie pierwszy)
  const lista = s.media || [], nr = Math.min(stan.medium, lista.length - 1), m = lista[nr];
  if (!m) return "";
  return (m.film ? '<video src="' + e(m.adres) + '" muted loop autoplay playsinline></video><i></i>' : '<img src="' + e(m.adres) + '" alt="">') +
    (lista.length > 1 ? "<b>" + (nr + 1) + " / " + lista.length + "</b>" : "");
}
function miniatura(s) {
  if (stan.mediumDla !== s.id) { stan.mediumDla = s.id; stan.medium = 0; }
  return (s.media || []).length ? '<button type="button" class="miniatura" data-powieksz aria-label="Powiększ obraz">' + trescMedium(s) + "</button>" : "";
}
function pokazMedium(i) {                                       // i: numer od 0 — pokazuje na całym ekranie; poza zakresem zamyka powiększenie
  const s = stan.m.sprawy[stan.sprawa], lista = (s && s.media) || [], k = szczegol.querySelector(".miniatura");
  if (!k || i < 0 || i >= lista.length) {
    document.body.classList.remove("obraz-duzy");
    stan.medium = 0;
    if (k && s) k.innerHTML = trescMedium(s);
    return false;
  }
  stan.medium = i;
  k.innerHTML = trescMedium(s);
  document.body.classList.add("obraz-duzy");
  const film = k.querySelector("video");
  if (film) { film.controls = true; film.muted = false; film.play().catch(() => { film.muted = true; film.play().catch(() => {}); }); }
  return true;
}
function trescSprawy(i) {
  const m = stan.m, s = m.sprawy[i];
  if (!s) return "Kolejka spraw jest pusta.";
  return JSON.stringify({ numer: i + 1, wszystkich: m.sprawy.length, rodzaj: s.typ === "raport" ? "raport z pytaniem o dalszą pracę" : s.typ === "decyzja" ? "decyzja z jednym podpisem, czeka na potwierdzenie osoby: " + ja() : "pytanie otwarte", dzial: s.dzial,
    tytul: s.tytul, pytanie: s.pytanie || "", opis: skroc(s.opis, 700), dla_kogo: NAZWA_OSOBY[s.osoba] || "", obrazow: (s.media || []).filter((x) => !x.film).length, filmow: (s.media || []).filter((x) => x.film).length, autor: s.autor || "" });
}
function trescPokoju(id) {
  const m = stan.m;
  if (id === "sesja") return m.sprawy.length ? "W kolejce jest spraw: " + m.sprawy.length + ". Na ekranie: " + trescSprawy(stan.sprawa) : "Nic nie czeka na decyzję.";
  if (id === "dzis") return JSON.stringify({ czeka_spraw: m.sprawy.length, dla_karola: m.licz.karol, dla_pawla: m.licz.pawel, wspolne: m.licz.razem, raporty: m.licz.raporty,
    pilnych_zadan: m.pilne.length, prace_w_toku: m.prace.slice(0, 4).map((x) => x.tytul || ""), ostatnie_raporty: m.nowosci.slice(0, 5).map((x) => x.t) });
  if (id === "plan") {
    const h = m.harm;
    return h ? JSON.stringify({ dni_do_premiery: h.doPremiery, premiera: h.premOd ? dzienSlowami(h.premOd) : "", uwaga: "terminy to propozycja agenta, ludzie ich jeszcze nie zatwierdzili",
      watki: h.wiersze.map((w) => ({ co: w.n, kto: w.kto, koniec: dzienSlowami(w.do) })), zadania_zrobione: m.zrobione, zadania_otwarte: m.otwarte }) : "Nie ma jeszcze harmonogramu z terminami.";
  }
  if (id === "wytwornia") return JSON.stringify({ pomyslow: m.pomysly.length, lista: m.pomysly.slice(0, 12).map((x) => ({ nazwa: x.nazwa, etap: m.nazwyEtapow[x.etap] || x.etap || "", ocena_na_30: x.ocena_agenta })) });
  if (id === "marketing") { const k = m.mkt || {}; return JSON.stringify({ klipow_do_akceptacji: k.czeka || 0, najnowszy_klip: (k.najnowszy || {}).tytul || "", kredytow_zostalo: (k.budzet || {}).zostalo, konta_podlaczone: !!(k.postiz || {}).konta }); }
  return JSON.stringify({ pokoje: KOLEJ.map((x) => POKOJE[x].t), czeka_spraw: m.sprawy.length, dni_do_premiery: (m.harm || {}).doPremiery });
}
function pokazSpraweAgenta(i) {
  const n = stan.m.sprawy.length;
  if (!n) return "Kolejka spraw jest pusta.";
  stan.sprawa = Math.max(0, Math.min(n - 1, i));
  if (stan.otwarty === "sesja") pokaz("sesja", true); else otworz("sesja");
  wyslijScene({ sprawa: stan.m.sprawy[stan.sprawa].id, pokoj: "sesja" });
  return trescSprawy(stan.sprawa);
}
const NARZEDZIA = {
  stan_panelu: () => JSON.stringify({ pokoj_na_ekranie: stan.otwarty || "calosc", rozmawia: ja(), czeka_spraw: stan.m.sprawy.length, decyzji_na_podpis_drugiej_osoby: stan.m.naPodpis || 0, dzialy: stan.m.dzialy.map((d) => d.n + ": " + d.sprawy.length),
    biezaca_sprawa: stan.m.sprawy.length ? JSON.parse(trescSprawy(stan.sprawa)) : null, zapis_w_toku: stan.czeka ? stan.czeka.opis : "", dni_do_premiery: (stan.m.harm || {}).doPremiery, tylko_do_czytania: BEZ_ZAPISU }),
  pokaz_pokoj: (a) => {
    const id = String(a.pokoj || "");
    if (id !== "calosc" && !POKOJE[id]) return "Nie ma takiego pokoju. Są: calosc, dzis, sesja, wytwornia, plan, marketing.";
    idzDo(id === "calosc" ? "" : id);
    return trescPokoju(id === "calosc" ? "" : id);
  },
  pokaz_sprawe: (a) => pokazSpraweAgenta((parseInt(a.numer, 10) || 1) - 1),
  nastepna_sprawa: () => (stan.sprawa + 1 >= stan.m.sprawy.length
    ? "To była ostatnia sprawa w kolejce." + (stan.m.sprawy.length > 1 ? " Wcześniejsze sprawy bez decyzji nadal czekają — pokaz_sprawe z numerem 1 wraca na początek." : "")
    : pokazSpraweAgenta(stan.sprawa + 1)),
  poprzednia_sprawa: () => (stan.sprawa <= 0 ? "To jest pierwsza sprawa w kolejce. " + trescSprawy(0) : pokazSpraweAgenta(stan.sprawa - 1)),
  zapisz_decyzje: (a) => {
    const s = stan.m.sprawy[stan.sprawa], popraw = a.decyzja === "do_poprawy";
    if (BEZ_ZAPISU) return "To jest podgląd tylko do czytania. Decyzje zapisuje się w panelu na komputerze.";
    if (!s) return "Nie ma sprawy na ekranie.";
    if (s.typ === "pytanie" && a.decyzja === "nieaktualna") return NARZEDZIA.zapisz_odpowiedz({ tekst: a.komentarz || "", nieaktualne: true });
    if (s.typ === "decyzja") {                                  // decyzja z jednym podpisem: odpowiada tylko osoba, na którą czeka
      const akcja = { zgoda: "zgoda", brak_zgody: "sprzeciw", do_rozmowy: "rozmowa", nieaktualna: "nieaktualna" }[a.decyzja];
      if (!akcja) return "Na ekranie jest decyzja do potwierdzenia. Dozwolone: zgoda, brak_zgody, do_rozmowy, nieaktualna.";
      if (stan.scena.obce) return "Druga osoba właśnie zapisuje tę sprawę.";
      const powod = akcja === "sprzeciw" ? String(a.komentarz || "").trim() : "";
      zaplanuj("„" + NAPIS_POTWIERDZENIA[akcja] + "” — " + skroc(s.tytul, 70) + (powod ? ": " + skroc(powod, 120) : ""), () => potwierdzDecyzje(akcja, powod, s));
      return "Zaplanowane: " + NAPIS_POTWIERDZENIA[akcja].toLowerCase() + ", decyzja „" + skroc(s.tytul, 80) + "”. Zapis za 6 sekund z podpisem: " + ja() + ". Powiedz to jednym zdaniem i przejdź dalej narzędziem nastepna_sprawa.";
    }
    if (s.typ !== "raport") return "Na ekranie jest pytanie otwarte. Potrzebna jest treść odpowiedzi — użyj zapisz_odpowiedz.";
    if (a.decyzja !== "akceptuje" && !popraw) return "Nieznana decyzja. Dozwolone: akceptuje, do_poprawy.";
    if (stan.scena.obce) return "Druga osoba właśnie zapisuje tę sprawę.";
    const kom = popraw ? String(a.komentarz || "").trim() : "";
    zaplanuj((popraw ? "„Do poprawy” — " : "„Akceptuję” — ") + skroc(s.tytul, 70) + (kom ? ": " + skroc(kom, 120) : ""), () => decyzja(popraw ? "do_poprawy" : "zaakceptowane", kom, s));
    return "Zaplanowane: " + (popraw ? "do poprawy" : "akceptacja") + ", raport „" + skroc(s.tytul, 80) + "”. Zapis za 6 sekund z podpisem: " + ja() + ". Powiedz to jednym zdaniem i przejdź dalej narzędziem nastepna_sprawa.";
  },
  zapisz_odpowiedz: (a) => {
    const s = stan.m.sprawy[stan.sprawa], nieakt = a.nieaktualne === true || a.nieaktualne === "true";
    let tekst = String(a.tekst || "").trim();
    if (BEZ_ZAPISU) return "To jest podgląd tylko do czytania. Odpowiedzi zapisuje się w panelu na komputerze.";
    if (!s) return "Nie ma sprawy na ekranie.";
    if (s.typ !== "pytanie") return "Na ekranie jest raport, nie pytanie. Użyj zapisz_decyzje.";
    if (nieakt && !/^nieaktualne/i.test(tekst)) tekst = "nieaktualne" + (tekst ? " — " + tekst : "");   // panel zamyka pytanie, którego odpowiedź zaczyna się tym słowem
    if (tekst.length < 2) return "Brakuje treści odpowiedzi.";
    if (stan.scena.obce) return "Druga osoba właśnie zapisuje tę sprawę.";
    zaplanuj("Odpowiedź: „" + skroc(tekst, 160) + "”", () => zapiszOdpowiedz(tekst, s));
    return "Zaplanowane: odpowiedź na pytanie „" + skroc(s.tytul, 80) + "”. Zapis za 6 sekund z podpisem: " + ja() + ". Powiedz to jednym zdaniem i przejdź dalej narzędziem nastepna_sprawa.";
  },
  zapisz_ustalenie: (a) => {
    const tytul = String(a.tytul || "").trim(), tresc = String(a.tresc || "").trim();
    if (BEZ_ZAPISU) return "To jest podgląd tylko do czytania. Ustalenia zapisuje się w panelu na komputerze.";
    if (tytul.length < 3 || tytul.length > 120) return "Tytuł ustalenia: krótko, od 3 do 120 znaków.";
    if (tresc.length < 3) return "Brakuje treści ustalenia.";
    if (stan.scena.obce) return "Druga osoba właśnie coś zapisuje. Spróbuj za chwilę.";
    zaplanuj("Ustalenie: „" + skroc(tytul, 90) + "”", () => zapiszUstalenie(tytul, skroc(tresc, 1500)));
    return "Zaplanowane: nowa decyzja „" + skroc(tytul, 80) + "” w Rejestrze decyzji, obowiązuje od razu. Zapis za 6 sekund z podpisem: " + ja() + ". Powiedz to jednym zdaniem i wróć do sprawy na ekranie.";
  },
  pokaz_obraz: (a) => {
    const s = stan.m.sprawy[stan.sprawa], lista = (s && s.media) || [], n = parseInt(a.numer, 10) || 0;
    if (!lista.length) return "Ta sprawa nie ma obrazów ani filmu.";
    if (n <= 0) { pokazMedium(-1); return "Zamknąłem powiększenie."; }
    if (n > lista.length) return "Ta sprawa ma tylko " + lista.length + " (obrazy i filmy razem).";
    if (stan.otwarty !== "sesja") return "Najpierw pokaż sprawę (pokaz_sprawe), potem obraz.";
    pokazMedium(n - 1);
    return "Na całym ekranie jest teraz " + (lista[n - 1].film ? "film" : "obraz") + " " + n + " z " + lista.length + ".";
  },
  cofnij_zapis: () => { if (!stan.czeka) return "Nic się teraz nie zapisuje."; cofnij(false); return "Cofnięte — nic nie zostało zapisane."; },
};
window.bcNarzedziaPrzewodnika = NARZEDZIA;                        // do prób narzędzi przewodnika bez rozmowy (konsola przeglądarki)
function rysujDok() {
  const dok = $("dok");
  if (!dok) return;
  const p = stan.przew, t = przewodnik.trybRozmowy(), akt = przewodnik.aktywny();
  const gosc = !akt && wspolny.wPokoju(), prowadzacy = wspolny.inni().find((o) => o.prowadzi);   // gość: jest w rozmowie, a przewodnik działa u drugiej osoby
  const wyl = !!p.wylaczony, drugi = wspolny.rozmowca();         // przewodnik wyłączony (D-253): pasek tylko przy rozmowie między ludźmi
  dok.hidden = wyl ? !(akt || wspolny.wPokoju() || drugi) : !p.dostepny && !akt && !wspolny.dostepny();
  dok.dataset.tryb = t;
  $("dok-tytul").textContent = gosc ? (prowadzacy ? "Przewodnik u: " + prowadzacy.kto : "W rozmowie") : wyl && !akt ? "Rozmowa" : t === "laczy" ? "Łączę…" : t === "mowi" ? "Przewodnik mówi" : t === "slucha" ? (p.wyciszony ? "Mikrofon wyciszony" : "Słucham") : "Przewodnik";
  $("dok-napis").textContent = akt ? p.agent || "…" : gosc ? (wspolny.polaczony() ? "Słyszycie się nawzajem." : "Czekam na drugą osobę…")
    : wyl ? (drugi ? String(drugi.kto || "Druga osoba").split(" ")[0] + " jest w rozmowie." : "") : "Poprowadzę Cię głosem po całym panelu.";
  $("dok-ty").textContent = akt && p.ty ? "Ty: " + p.ty : "";
  $("dok-start").querySelector("span").textContent = akt || gosc ? "Zakończ" : wspolny.rozmowca() ? "Dołącz" : "Rozmawiaj";
  $("dok-start").classList.toggle("drugi", akt || gosc);
  $("dok-cisza").hidden = !(akt || gosc);
  $("dok-cisza").textContent = p.wyciszony ? "Włącz mikrofon" : "Wycisz";
  const scStan = $("sp-stan"), scNapis = $("sp-napis"), scTy = $("sp-ty");               // te same napisy na środku pokoju Sesja
  if (scStan) scStan.textContent = akt || gosc ? $("dok-tytul").textContent : "";
  if (scNapis) scNapis.textContent = akt ? p.agent || "" : gosc ? $("dok-napis").textContent : "";
  if (scTy) scTy.textContent = akt && p.ty ? "Ty: " + p.ty : "";
  document.body.classList.toggle("z-dokiem", !dok.hidden);
  document.body.classList.toggle("przewodnik-aktywny", akt);
  if (akt || t === "wyl") document.body.classList.toggle("agent-mowi", t === "mowi");
}
function panelPrzewodnika() {
  return '<section class="blok"><h3>Przewodnik</h3><div class="pole"><span class="podpis">' + (przewodnik.aktywny() ? "Rozmowa trwa — mów normalnie. Zapisuję dopiero po Twoich słowach, z odliczaniem na cofnięcie."
    : "Prowadzi głosem przez sprawy i pokoje. Zaczyna od razu od pierwszej sprawy.") + '</span><div id="napisy" class="napisy"></div><div id="czeka"></div><div id="zdanie"></div>' +
    '<details class="prywatnosc"><summary>Prywatność głosu</summary><p>Rozmowa z przewodnikiem idzie przez usługę ElevenLabs: trafia tam dźwięk z mikrofonu i treść rozmowy (także do modelu językowego, z którego ta usługa korzysta). Nie włączaj jej przy rozmowach o pieniądzach, umowach albo ludziach.</p></details></div></section>';
}
function powiedzPrzewodnikowi(tekst) { if (przewodnik.aktywny()) przewodnik.kontekst(tekst); }
function poZapisie(opis) {
  if (!przewodnik.aktywny()) return;
  przewodnik.kontekst("Zapis wykonany: " + opis + ". " + (stan.m.sprawy.length ? "Na ekranie jest teraz: " + trescSprawy(stan.sprawa) : "Kolejka spraw jest pusta."));
}
function zostanNa(id) {                                         // po odświeżeniu kolejki ekran zostaje na tej samej sprawie
  if (!id) return;
  const i = stan.m.sprawy.findIndex((x) => x.id === id);
  if (i >= 0 && i !== stan.sprawa) { stan.sprawa = i; if (stan.otwarty === "sesja") pokaz("sesja", true); }
}
async function przewodnikStart() {
  if (przewodnik.aktywny() || !stan.m) return;
  if (!stan.przew.dostepny) { otworz("sesja"); return; }
  if (stan.prowadzi) prowadz(false);                            // dawny tryb głosowy ustępuje przewodnikowi
  const m = stan.m, n = m.sprawy.length, imie = String(ja()).split(" ")[0];
  stan.kolejnosc = m.sprawy.map((s) => s.id);                   // do końca rozmowy numery spraw się nie zmieniają
  if (n) {
    stan.sprawa = 0;
    if (stan.otwarty === "sesja") pokaz("sesja", true); else otworz("sesja");
    wyslijScene({ sprawa: m.sprawy[0].id, pokoj: "sesja" });
  }
  const zmienne = { imie: imie === "Ty" ? "" : imie,
    powitanie: n ? odmiana(n, "Czeka jedna sprawa.", "Czekają " + n + " sprawy.", "Czeka " + n + " spraw.") : "Nic nie czeka dziś na decyzję.",
    pierwsza: n ? "Zaczynam od pierwszej, masz ją na ekranie. " + kwestia(m.sprawy[0]) : "Mogę pokazać plan do premiery albo to, co zmieniło się ostatnio. Co wolisz?" };
  Object.assign(stan.przew, { agent: "", ty: "", wyciszony: false });
  ustawSilnikMowy(() => Promise.resolve(false));                // w rozmowie z przewodnikiem dawny głos milczy
  try {
    const r = CHMURA ? await chmura("/api/przewodnik/rozmowa", true) : await api("/api/przewodnik/rozmowa", { metoda: "POST", cialo: {}, czas: 20000 });
    await przewodnik.start({ adres: r.signed_url, zmienne: zmienne, narzedzia: NARZEDZIA,
      naTryb: () => { rysujDok(); },
      naWypowiedz: (w) => {
        if (w.kto === "agent") stan.przew.agent = skroc(w.tekst, 240);
        else if (w.kto === "ty") { stan.przew.ty = skroc(w.tekst, 120); stan.napisy.push({ tekst: w.tekst, koncowy: true }); if (stan.napisy.length > 12) stan.napisy.shift(); odswiezAgenta(); }
        rysujDok();
      },
      naBlad: (k) => grzanka("Przewodnik: " + skroc(k, 160), true),
      naKoniec: (powod) => {
        stan.kolejnosc = null;
        ustawGlos(stan.glos, true);
        wspolny.ustawProwadzenie(false);
        zepnijPokojZPrzewodnikiem();
        if (powod) grzanka("Rozmowa z przewodnikiem przerwana: " + skroc(powod, 140), true);
        rysujDok();
        if (stan.otwarty === "sesja") pokaz("sesja", true);
      } });
    rysujDok();
    if (stan.otwarty === "sesja") pokaz("sesja", true);
  } catch (err) {
    stan.kolejnosc = null;
    ustawGlos(stan.glos, true);
    grzanka(err.message || "Nie udało się zacząć rozmowy z przewodnikiem.", true);
    rysujDok();
  }
}
// ---------------------------------------------------------------- wspólny pokój (pokoj.js): obie osoby w jednej rozmowie z przewodnikiem
let odlaczGlos = null, odlaczWysylke = null;
const agentGdzies = () => przewodnik.aktywny() || wspolny.inni().some((o) => o.prowadzi);
function zepnijPokojZPrzewodnikiem() {                          // tam, gdzie działa przewodnik: druga osoba go słyszy i jest przez niego słyszana
  if (odlaczGlos) { odlaczGlos(); odlaczGlos = null; }
  if (odlaczWysylke) { odlaczWysylke(); odlaczWysylke = null; }
  if (!przewodnik.aktywny() || !wspolny.wPokoju()) return;
  const glos = wspolny.glosDrugiejOsoby(), agent = przewodnik.strumienAgenta();
  if (glos) odlaczGlos = przewodnik.dolozGlos(glos);
  if (agent) odlaczWysylke = wspolny.dolozDoWysylki(agent);
}
function napisPrzyciskuAgenta() {
  if (stan.przew.wylaczony) {                                   // D-253: bez przewodnika i bez dawnego głosu przeglądarki; tylko rozmowa między Wami
    if (!wspolny.dostepny() || wspolny.wPokoju()) return "";    // w rozmowie „Wycisz” i „Wyjdź” są przy osobach
    return wspolny.rozmowca() ? "Dołącz do rozmowy" : "Rozmowa głosowa";
  }
  if (!stan.przew.dostepny && !wspolny.dostepny()) return stan.prowadzi ? "Zatrzymaj agenta" : "Agent prowadzi: włącz";
  if (wspolny.wPokoju()) return agentGdzies() ? "Zakończ rozmowę" : "Włącz przewodnika";
  if (przewodnik.aktywny()) return "Zakończ rozmowę";
  return wspolny.rozmowca() ? "Dołącz do rozmowy" : "Rozmawiaj z przewodnikiem";
}
function trescWspolnej() {                                      // kto jest w panelu i w rozmowie
  const wR = wspolny.wPokoju(), lista = (wR ? [{ kto: wspolny.jestem(), w_rozmowie: true, ja: true }] : []).concat(wspolny.inni());
  return '<div class="zetony">' + lista.map((o) => '<span class="zeton' + (o.w_rozmowie ? " mowi" : "") + '">' + e(o.kto) + " <b>" +
    (o.ja ? (wspolny.czyWyciszony() ? "wyciszony" : "w rozmowie") : o.w_rozmowie ? (wR && !wspolny.polaczony() ? "łączy się" : "w rozmowie") : "w panelu") + "</b></span>").join("") + "</div>" +
    (wR ? '<div class="wiersz"><button type="button" class="guzik drugi maly" data-pokoj-wycisz>' + (wspolny.czyWyciszony() ? "Włącz mikrofon" : "Wycisz") + "</button>" +
      (agentGdzies() ? "" : '<button type="button" class="guzik drugi maly" data-wyjdz>Wyjdź</button>') + "</div>" : "");
}
function odswiezPokoj() {
  const k = $("rozmowa"), g = szczegol.querySelector("[data-prowadz]");
  if (k && wspolny.dostepny()) k.innerHTML = trescWspolnej();
  if (g && g.lastChild) { const n = napisPrzyciskuAgenta(); g.lastChild.textContent = n; g.hidden = !n; }
  if (stan.d) rysujPasek(stan.d);
  rysujDok();
}
function naScenePokoju(sc) {                                    // druga osoba (albo przewodnik u niej) pokazała sprawę albo pokój — idziemy za nią
  if (sc.sprawa && stan.m) {
    const i = stan.m.sprawy.findIndex((x) => x.id === sc.sprawa);
    if (i >= 0 && i !== stan.sprawa) { stan.sprawa = i; if (stan.otwarty === "sesja") pokaz("sesja", true); }
  }
  if (typeof sc.pokoj === "string" && sc.pokoj) {
    const cel = sc.pokoj === "calosc" ? "" : sc.pokoj;
    if ((stan.otwarty || "") !== cel) { if (cel && POKOJE[cel]) otworz(cel); else if (!cel) zamknij(); }
  }
}
async function wyjdzZPokoju() {
  if (przewodnik.aktywny()) await przewodnik.stop();
  wspolny.rozlacz();
  zepnijPokojZPrzewodnikiem();
  odswiezPokoj();
}
async function przelaczPrzewodnika() {                          // jeden przycisk: dołącz do wspólnej rozmowy; przewodnika zaczyna pierwsza osoba
  if (!wspolny.dostepny()) { if (przewodnik.aktywny()) przewodnik.stop(); else przewodnikStart(); return; }
  if (wspolny.wPokoju() && agentGdzies()) { wyjdzZPokoju(); return; }
  if (!wspolny.wPokoju()) {
    try { await wspolny.dolacz(); } catch (err) { grzanka("Brak zgody na mikrofon — bez niego nie dołączysz do rozmowy.", true); return; }
  }
  const prowadzacy = wspolny.inni().find((o) => o.prowadzi);
  if (prowadzacy) {                                             // przewodnik już działa u drugiej osoby — tylko dołączam
    if (stan.otwarty !== "sesja") otworz("sesja");
    grzanka("Dołączasz do rozmowy. Przewodnika prowadzi " + prowadzacy.kto + ".");
  } else if (stan.przew.dostepny) {
    await przewodnikStart();
    if (przewodnik.aktywny()) { wspolny.ustawProwadzenie(true); zepnijPokojZPrzewodnikiem(); }
  } else if (stan.otwarty !== "sesja") otworz("sesja");
  odswiezPokoj();
}
async function wczytajPokoj() {
  if (BEZ_ZAPISU) return;
  let o = null;
  if (CHMURA) o = { baza: "", zeton: "", ja: ktoWChmurze() };
  else { const p = await pobierz("/api/chmura/pokoj"); if (p && p.adres && p.zeton) o = { baza: p.adres, zeton: p.zeton, ja: p.kto }; }
  if (!o || !o.ja) return;
  wspolny.ustaw(Object.assign(o, { naStan: odswiezPokoj, naScene: naScenePokoju, naGlos: () => { zepnijPokojZPrzewodnikiem(); odswiezPokoj(); } }));
  window.bcPokoj = wspolny;                                       // do prób bez klikania (konsola przeglądarki)
}
async function wczytajPrzewodnika() {
  const s = CHMURA ? await chmura("/api/przewodnik").catch(() => null) : STATYCZNY ? null : await pobierz("/api/przewodnik");
  Object.assign(stan.przew, { dostepny: !!(s && s.dostepny), powod: (s && s.powod) || "", wylaczony: !!(s && s.wylaczony) });
  rysujDok();
  if (stan.m) rysujPlansze();
  if (stan.otwarty) pokaz(stan.otwarty, true);
}

// ---------------------------------------------------------------- pasek, taśma, odświeżanie
function rysujPasek(d) {
  const lista = ((d.konf || {}).gry || {}).lista || [];
  $("gry").innerHTML = [{ id: "wszystkie", nazwa: "Wszystko" }].concat(lista.filter((g) => g.stan === "aktywna" || g.id === stan.gra)).map((g) =>
    '<button type="button" data-gra="' + e(g.id) + '" aria-pressed="' + (g.id === stan.gra) + '">' + e(g.nazwa) + "</button>").join("");
  const ja = (CHMURA && ktoWChmurze()) || (d.ja || {}).kto || "", obecni = ((d.obec || {}).panel || []).filter((o) => o.kto && o.kto !== ja).slice(0, 3);
  $("ludzie").innerHTML = (ja ? '<div class="osoba"><i class="awatar">' + e(inicjal(ja)) + "</i><span><strong>" + e(ja.split(" ")[0]) + "</strong> · tutaj</span></div>" : "") +
    obecni.map((o) => '<div class="osoba"><i class="awatar" style="--pierscien:var(--fiolet)">' + e(inicjal(o.kto)) + "</i><span><strong>" + e(String(o.kto).split(" ")[0]) + "</strong> · w panelu</span></div>").join("") +
    wspolny.inni().filter((o) => !obecni.some((x) => String(x.kto).split(" ")[0] === o.kto)).map((o) => '<div class="osoba"><i class="awatar" style="--pierscien:var(--fiolet)">' + e(inicjal(o.kto)) +
      "</i><span><strong>" + e(o.kto) + "</strong> · " + (o.w_rozmowie ? "w rozmowie" : "w panelu") + "</span></div>").join("");
  $("tryb-czytania").hidden = !BEZ_ZAPISU;
}
function rysujTasme(m) {
  const pozycje = m.raportyOstatnie.map((r) => "<span><b>" + godzina(r.czas) + "</b><em>" + e(String(r.kto || "").replace(/Claude(?: Code)?/, "agent")) + "</em>" + e(r.tytul) + "</span>").join("");
  $("tor").innerHTML = pozycje ? pozycje + pozycje : "<span>Brak nowych zdarzeń.</span>";
}
function tyk() { const d = new Date(); $("zegar").textContent = dwie(d.getHours()) + ":" + dwie(d.getMinutes()); }
async function odswiez(wymus) {
  const d = await wczytaj();
  if (!d.plan && !d.raporty) { if (!stan.d) $("laduje").textContent = "Nie udało się wczytać danych panelu."; return; }
  const odcisk = JSON.stringify([d.plan && d.plan.wersje, d.raporty, d.prace, d.mkt, (d.harm || {}).zmieniono, (d.obec || {}).panel, d.nakladka]);
  if (!wymus && odcisk === stan.odcisk) return;
  stan.odcisk = odcisk;
  stan.d = d;
  const naEkranie = stan.m && (stan.m.sprawy[stan.sprawa] || {}).id;
  stan.m = zbuduj(d);
  const tam = naEkranie ? stan.m.sprawy.findIndex((x) => x.id === naEkranie) : -1;   // ta sama sprawa, nie ten sam numer
  if (tam >= 0) stan.sprawa = tam;
  else if (stan.sprawa >= stan.m.sprawy.length) stan.sprawa = 0;
  rysujPasek(d);
  rysujPlansze();
  rysujTasme(stan.m);
  $("laduje").hidden = true;
  const pisane = $("odp-tekst");
  if (stan.otwarty) { plansza.classList.add("gotowa"); celujOdRazu(stan.otwarty); if (wymus || !(pisane && pisane.value)) pokaz(stan.otwarty, true); }
  setTimeout(() => plansza.classList.add("gotowa"), 1200);
}

// ---------------------------------------------------------------- zdarzenia
plansza.addEventListener("click", (ev) => {
  if (ev.target.closest("[data-przewodnik]")) { if (stan.przew.wylaczony) otworz("sesja"); else przelaczPrzewodnika(); return; }
  const k = ev.target.closest(".pokoj");
  if (k) { otworz(k.dataset.id); powiedzPrzewodnikowi("Człowiek sam otworzył pokój " + POKOJE[k.dataset.id].t + ". " + trescPokoju(k.dataset.id)); }
});
plansza.addEventListener("keydown", (ev) => {
  if ((ev.key === "Enter" || ev.key === " ") && ev.target.classList.contains("pokoj")) { ev.preventDefault(); otworz(ev.target.dataset.id); }
});
plansza.addEventListener("pointermove", (ev) => {
  const k = ev.target.closest(".pokoj");
  if (!k || stan.otwarty) return;
  const r = k.getBoundingClientRect();
  k.style.setProperty("--mx", ev.clientX - r.left + "px");
  k.style.setProperty("--my", ev.clientY - r.top + "px");
  k.style.setProperty("--ry", (((ev.clientX - r.left) / r.width - 0.5) * 5).toFixed(2) + "deg");     // kafel przechyla się za wskaźnikiem
  k.style.setProperty("--rx", ((0.5 - (ev.clientY - r.top) / r.height) * 5).toFixed(2) + "deg");
});
szczegol.addEventListener("click", (ev) => {
  const idz = ev.target.closest("[data-idz]"), sprawa = ev.target.closest("[data-sprawa]"), dec = ev.target.closest("[data-decyzja]"), krokEl = ev.target.closest("[data-krok]");
  if (idz) otworz(idz.dataset.idz);
  else if (ev.target.closest("[data-wyjdz]")) wyjdzZPokoju();
  else if (ev.target.closest("[data-pokoj-wycisz]")) { wspolny.wycisz(!wspolny.czyWyciszony()); przewodnik.wycisz(wspolny.czyWyciszony()); stan.przew.wyciszony = wspolny.czyWyciszony(); odswiezPokoj(); }
  else if (ev.target.closest("[data-prowadz]")) {
    if (stan.przew.wylaczony) { if (wspolny.dostepny() && !wspolny.wPokoju()) przelaczPrzewodnika(); }   // D-253: tylko dołączenie do rozmowy między Wami
    else if (stan.przew.dostepny || wspolny.dostepny()) przelaczPrzewodnika(); else prowadz(!stan.prowadzi);
  }
  else if (ev.target.closest("[data-cofnij]")) cofnij(false);
  else if (ev.target.closest("[data-zdanie]")) poprosOZdanie();
  else if (ev.target.closest("[data-proba-glosu]")) mow("Cześć, tu agent panelu. Tak brzmi ten głos.");
  else if (ev.target.closest("[data-rozmowa]")) rozmowaAkcja(ev.target.closest("[data-rozmowa]").dataset.rozmowa);
  else if (ev.target.closest("[data-odpowiedz]")) zapiszOdpowiedz(($("odp-tekst") || {}).value);
  else if (ev.target.closest("[data-powieksz]")) pokazMedium(document.body.classList.contains("obraz-duzy") ? stan.medium + 1 : stan.medium);   // kolejne kliknięcia: następny obraz, po ostatnim zamknij
  else if (ev.target.closest("[data-popraw]")) {                // pierwsze kliknięcie odsłania pole „co poprawić”, drugie zapisuje
    const pole = $("odp-tekst"), guzik = ev.target.closest("[data-popraw]");
    if (pole && pole.hidden) { pole.hidden = false; pole.focus(); guzik.textContent = "Wyślij do poprawy"; } else decyzja("do_poprawy");
  }
  else if (ev.target.closest("[data-potwierdz]")) {             // „Brak zgody”: pierwsze kliknięcie odsłania pole na powód, drugie zapisuje; pozostałe zapisują od razu
    const guzik = ev.target.closest("[data-potwierdz]"), akcja = guzik.dataset.potwierdz, pole = $("odp-tekst");
    if (akcja === "sprzeciw" && pole && pole.hidden) { pole.hidden = false; pole.focus(); guzik.textContent = "Zapisz brak zgody"; }
    else potwierdzDecyzje(akcja, akcja === "sprzeciw" && pole ? pole.value : "");
  }
  else if (dec) decyzja(dec.dataset.decyzja);
  else if (krokEl) { krok(Number(krokEl.dataset.krok)); powiedzPrzewodnikowi("Człowiek sam przeszedł do sprawy: " + trescSprawy(stan.sprawa)); }
  else if (sprawa) { ustawSprawe(Number(sprawa.dataset.sprawa)); wyslijScene({ sprawa: (stan.m.sprawy[stan.sprawa] || {}).id || "" }); zapowiedz(); powiedzPrzewodnikowi("Człowiek sam wybrał sprawę: " + trescSprawy(stan.sprawa)); }
});
$("wstecz").addEventListener("click", zamknij);
$("agent-pasek").addEventListener("click", () => prowadz(false));
$("dok-start").addEventListener("click", () => (wspolny.wPokoju() ? wyjdzZPokoju() : przelaczPrzewodnika()));
$("dok-cisza").addEventListener("click", () => { stan.przew.wyciszony = !stan.przew.wyciszony; przewodnik.wycisz(stan.przew.wyciszony); wspolny.wycisz(stan.przew.wyciszony); rysujDok(); });
szczegol.addEventListener("change", (ev) => { if (ev.target.id === "glos-wybor") ustawGlos(ev.target.value); });
mapka.addEventListener("click", (ev) => { const b = ev.target.closest("button"); if (b) otworz(b.dataset.do); });
[sasiadL, sasiadP].forEach((b) => b.addEventListener("click", () => otworz(b.dataset.do)));
$("gry").addEventListener("click", (ev) => {
  const b = ev.target.closest("button");
  if (!b || b.dataset.gra === stan.gra) return;
  stan.gra = b.dataset.gra;
  try { localStorage.setItem("bc.v2.gra", stan.gra); } catch (err) { /* nic */ }
  stan.sprawa = 0;
  odswiez(true);
});
document.addEventListener("keydown", (ev) => {
  if (ev.altKey || ev.ctrlKey || ev.metaKey || /^(INPUT|TEXTAREA|SELECT)$/.test((ev.target && ev.target.tagName) || "")) return;
  if (ev.key === "Escape") zamknij();
  else if (/^[1-5]$/.test(ev.key)) otworz(KOLEJ[Number(ev.key) - 1]);
  else if (stan.otwarty && ev.key === "ArrowLeft") otworz(sasiedni(stan.otwarty, -1));
  else if (stan.otwarty && ev.key === "ArrowRight") otworz(sasiedni(stan.otwarty, 1));
  else if (stan.otwarty === "sesja" && (ev.key === "ArrowDown" || ev.key === "ArrowUp")) { ev.preventDefault(); krok(ev.key === "ArrowDown" ? 1 : -1); }
});
window.addEventListener("hashchange", () => { const id = location.hash.slice(1); if (POKOJE[id]) otworz(id); else zamknij(); });
window.addEventListener("resize", () => { if (stan.otwarty) celujOdRazu(stan.otwarty); });

// ---------------------------------------------------------------- start
(async function start() {
  sluchajMowienia((czy) => { if (!przewodnik.aktywny()) document.body.classList.toggle("agent-mowi", !!czy); });
  ustawZrodloKuli(() => {
    if (przewodnik.aktywny()) return { tryb: przewodnik.trybRozmowy(), poziom: przewodnik.poziom() };
    if (wspolny.wPokoju()) { const glosnosc = wspolny.poziomZdalny(); return { tryb: glosnosc > 0.08 ? "mowi" : "slucha", poziom: glosnosc }; }   // gość: kula reaguje na to, co słyszy
    const mowi = document.body.classList.contains("agent-mowi");
    return { tryb: mowi ? "mowi" : stan.prowadzi ? "slucha" : "wyl", poziom: mowi ? 0.45 + 0.3 * Math.sin(Date.now() / 110) : 0 };
  });
  if (window.BC_BEZ_STAREGO === true) document.documentElement.classList.add("bez-starego");   // lekki eksport: nie ma starych widoków
  try {
    stan.wizyta = localStorage.getItem("bc.v2.wizyta");
    stan.gra = localStorage.getItem("bc.v2.gra") || "wszystkie";
  } catch (err) { /* prywatne okno: bez pamięci */ }
  tyk();
  setInterval(tyk, 20000);
  await odswiez(true);
  wczytajGlosy();
  wczytajPrzewodnika();
  wczytajPokoj();
  const zHasha = location.hash.slice(1);
  if (POKOJE[zHasha]) otworz(zHasha, true);
  setTimeout(() => { try { localStorage.setItem("bc.v2.wizyta", new Date().toISOString()); } catch (err) { /* nic */ } }, 45000);
  if (!BEZ_ZAPISU) setInterval(() => { if (!document.hidden) odswiez(false); }, 60000);
  if (!STATYCZNY) setInterval(sprawdzScene, 1200);
})();
