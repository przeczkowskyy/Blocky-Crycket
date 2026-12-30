// Harmonogram postów na górze zakładki Marketing: co wrzucić następne, co się teraz robi, plan dzień po dniu, pomysły bez
// terminu, posty do odhaczenia i ostatnio wrzucone. Dane: te same klipy co kolejka (`/api/marketing`); szczegóły posta
// (opis, komentarz, dźwięk, kroki) przychodzą w polu `plan` — serwer sprzed 30.12.2026 go nie zna i wtedy widać sam plan.

import { el, ikona, toast, arkusz, skroc, kopiuj } from "../wspolne/ui.js";

const NAZWY = { instagram: "Instagram", tiktok: "TikTok" };
const DZIEN = 86400000;
const SPOZNIONY_PO = 30 * 60000;
const SCHOWANE = ["odrzucony"];

const STATUSY = {
  zrobic: { tekst: "do zrobienia", kolor: "szary" },
  robi: { tekst: "robi się", kolor: "niebieski" },
  gotowe: { tekst: "gotowe do wrzucenia", kolor: "zielen" },
  spoznione: { tekst: "po terminie", kolor: "czerwien" },
  sprawdz: { tekst: "wrzucone tutaj?", kolor: "zloto" },        // na drugiej platformie już jest
  wrzucone: { tekst: "wrzucone", kolor: "fiolet" },
  blad: { tekst: "błąd", kolor: "czerwien" },
};

const pocztekDnia = (t) => { const d = new Date(t); d.setHours(0, 0, 0, 0); return d.getTime(); };
const czas = (iso) => { const t = iso ? new Date(iso).getTime() : NaN; return isNaN(t) ? null : t; };
const godzina = (t) => new Date(t).toLocaleTimeString("pl-PL", { hour: "2-digit", minute: "2-digit" });

function zaIle(t, teraz = Date.now()) {
  const min = Math.round(Math.abs(t - teraz) / 60000);
  const tekst = min < 60 ? `${min} min` : min < 24 * 60 ? `${Math.floor(min / 60)} h${min % 60 && min < 360 ? ` ${min % 60} min` : ""}` : `${Math.round(min / 1440)} dni`;
  return t >= teraz ? "za " + tekst : tekst + " temu";
}

function nazwaDnia(t, teraz = Date.now()) {
  const roznica = Math.round((pocztekDnia(t) - pocztekDnia(teraz)) / DZIEN);
  const pelna = new Date(t).toLocaleDateString("pl-PL", { weekday: "long", day: "numeric", month: "long" });
  const slowo = { "-1": "Wczoraj", 0: "Dziś", 1: "Jutro" }[roznica];
  return { slowo: slowo || pelna.charAt(0).toUpperCase() + pelna.slice(1), reszta: slowo ? pelna : "" };
}

const wpisPlatformy = (k, p) => (k.posty || []).find((x) => x.platforma === p && x.stan === "PUBLISHED");

/** Stan posta na jednej platformie — z tego samego klipu, który widać w kolejce. */
export function statusPostu(k, p, teraz = Date.now()) {
  if (wpisPlatformy(k, p) || (!k.posty && k.stan === "opublikowany")) return "wrzucone";
  if (k.stan === "produkcja" || k.stan === "montaz") return "robi";
  if (k.stan === "pomysl") return "zrobic";
  if (k.stan === "blad" || !k.wideo) return "blad";
  const t = czas(k.termin);
  return t !== null && t < teraz - SPOZNIONY_PO ? "spoznione" : "gotowe";
}

/** Podział klipów na części harmonogramu dla platformy `p`. */
export function ulozPlan(klipy, p, teraz = Date.now()) {
  const od = pocztekDnia(teraz);
  const w = { nastepny: null, robi: [], dni: [], odhaczyc: [], decyzje: [], zapas: [], wrzucone: [] };
  const poDniu = new Map();
  for (const k of klipy) {
    if (SCHOWANE.includes(k.stan) || !(k.platformy || []).includes(p)) continue;
    const s = statusPostu(k, p, teraz);
    const inne = (k.posty || []).find((x) => x.platforma !== p && x.stan === "PUBLISHED");
    const t = czas(k.termin) || (inne ? czas(inne.kiedy) : null);   // bez terminu, ale już na drugiej platformie = tamta data
    const wpis = { k, s, t };
    if (s === "wrzucone") {
      const kiedy = czas((wpisPlatformy(k, p) || {}).kiedy) || t;
      if (kiedy && kiedy >= od - 4 * DZIEN) w.wrzucone.push({ ...wpis, t: kiedy });
      if (!(t !== null && t >= od)) continue;                    // dzisiejszy, już wrzucony, zostaje też w planie dnia
    }
    if (s === "robi") w.robi.push(wpis);
    if (t === null) {
      if (["zrobic", "robi"].includes(s) || (s === "gotowe" && k.czeka)) w.decyzje.push(wpis);
      else if (s === "gotowe" && k.w_planie) w.zapas.push(wpis);
    } else if (t < od) {
      if (t >= od - 4 * DZIEN && s !== "blad" && s !== "robi") w.odhaczyc.push({ ...wpis, s: inne ? "sprawdz" : s === "gotowe" ? "spoznione" : s });
    } else {
      const d = pocztekDnia(t);
      if (!poDniu.has(d)) poDniu.set(d, []);
      poDniu.get(d).push(wpis);
    }
  }
  const wgCzasu = (a, b) => (a.t || 0) - (b.t || 0);
  const ostatni = Math.max(od + 3 * DZIEN, ...poDniu.keys());
  for (let d = od; d <= ostatni + 3600000 && w.dni.length < 21; d = pocztekDnia(d + DZIEN * 1.5)) {   // 1,5 dnia: zmiana czasu nie gubi doby
    w.dni.push({ dzien: d, posty: (poDniu.get(d) || []).sort(wgCzasu) });
  }
  const przyszle = w.dni.flatMap((d) => d.posty).filter((x) => x.s !== "wrzucone");
  w.nastepny = przyszle.find((x) => ["gotowe", "spoznione"].includes(x.s)) || przyszle[0] || null;
  w.wrzucone.sort((a, b) => b.t - a.t);
  w.odhaczyc.sort((a, b) => b.t - a.t);
  w.zapas.sort((a, b) => a.k.tytul.localeCompare(b.k.tytul, "pl", { numeric: true }));
  return w;
}

/**
 * harmonogram({ctx, dane, moze, platforma, ustawPlatforme, odswiez, otwarte}) → <section>.
 * `otwarte` (Set id) pamięta rozwinięte szczegóły między odświeżeniami.
 */
export function harmonogram({ ctx, dane, moze, platforma, ustawPlatforme, odswiez, otwarte }) {
  const p = platforma;
  const teraz = Date.now();
  const w = ulozPlan(dane.klipy || [], p, teraz);
  const szczegoly = (k) => (dane.plan || {})[k.id] || null;
  const reczne = (k) => ((szczegoly(k) || {}).reczne || {});

  async function wyslij(k, nazwa, cialo, komunikat, opcje) {
    try {
      await ctx.api(`/api/marketing/klip/${encodeURIComponent(k.id)}${nazwa ? "/" + nazwa : ""}`, { metoda: "POST", cialo });
      toast(komunikat, "ok", opcje);
      await odswiez();
    } catch (e) {
      toast(e.message, "blad");
    }
  }

  const wrzucone = (k) => wyslij(k, "opublikowany-recznie", { platforma: p, link: "" }, `Wrzucone na ${NAZWY[p]}`,
    dane.plan ? { akcja: { tekst: "Cofnij", fn: () => wyslij(k, "opublikowany-recznie", { platforma: p, cofnij: true }, "Cofnięte") } } : undefined);

  async function skopiuj(tekst, co) {
    if (await kopiuj(tekst)) toast(co + " skopiowany", "ok");
    else toast("Nie udało się skopiować. Przytrzymaj tekst i skopiuj ręcznie.", "blad");
  }

  function zmienTermin(k) {
    const d = new Date(czas(k.termin) || pocztekDnia(teraz + DZIEN) + 18 * 3600000);
    const dwie = (n) => String(n).padStart(2, "0");
    const pole = el("input", { class: "pole", type: "datetime-local",
      value: `${d.getFullYear()}-${dwie(d.getMonth() + 1)}-${dwie(d.getDate())}T${dwie(d.getHours())}:${dwie(d.getMinutes())}` });
    const ark = arkusz({ tytul: "Kiedy wrzucamy?", tresc: el("form", { class: "formularz", onsubmit: (e) => {
      e.preventDefault();
      ark.zamknij();
      wyslij(k, "", { termin: pole.value }, "Termin zmieniony");
    } }, el("p", { class: "cichy-tekst" }, k.tytul), pole, el("button", { class: "przycisk glowny", type: "submit" }, "Zapisz termin")) });
  }

  const obraz = (k, s) => el("a", { class: "mkt-plan-obraz", href: "#/marketing?klip=" + encodeURIComponent(k.id), "aria-label": "Otwórz: " + k.tytul },
    k.miniatura ? el("img", { src: k.miniatura, alt: "", loading: "lazy" }) : ikona(s === "robi" ? "narzedzie" : s === "zrobic" ? "zarowka" : "obraz"),
    k.czas_s ? el("span", null, Math.round(k.czas_s) + " s") : null);

  const chip = (s) => el("span", { class: "chip " + STATUSY[s].kolor }, s === "wrzucone" ? ikona("ok") : null, STATUSY[s].tekst);

  function drugaPlatforma(k) {
    const inna = (k.platformy || []).find((x) => x !== p);
    return inna && wpisPlatformy(k, inna) ? `${NAZWY[inna]}: wrzucone` : "";
  }

  function postep(k) {
    const r = k.produkcja || {};
    const koniec = czas(r.koniec);
    const kroki = r.etapow ? Math.round((Math.max(0, (r.numer || 1) - 1) / r.etapow) * 100) : null;
    return el("div", { class: "mkt-plan-postep" },
      el("span", null, r.stan === "blad" ? "Zatrzymane: " : "", r.etap || (k.stan === "montaz" ? "Montuje się" : "W kolejce do zrobienia"),
        r.etapow ? ` (${r.numer || 1} z ${r.etapow})` : ""),
      el("div", { class: "pasek" + (kroki === null ? " mkt-plan-nieokreslony" : "") }, el("div", { class: "pasek-wypelnienie", style: kroki === null ? null : { width: Math.max(6, kroki) + "%" } })),
      koniec ? el("span", { class: "cichy-tekst" }, koniec < teraz ? `miało być o ${godzina(koniec)}` : `gotowe ok. ${pocztekDnia(koniec) === pocztekDnia(teraz) ? "" : nazwaDnia(koniec).slowo.toLowerCase() + " "}${godzina(koniec)} (${zaIle(koniec)})`) : null);
  }

  const guzik = (klasa, nazwaIkony, tekst, onclick) => el("button", { class: "przycisk maly" + (klasa ? " " + klasa : ""), type: "button", onclick }, ikona(nazwaIkony), el("span", null, tekst));
  const plik = (href, nazwaIkony, tekst) => el("a", { class: "przycisk maly", href, download: "" }, ikona(nazwaIkony), el("span", null, tekst));
  const dalejEdytowalny = (k) => !["wysylanie", "zaplanowany", "opublikowany"].includes(k.stan);

  function doWgrania(k, s) {
    const plan = szczegoly(k) || {};
    const opis = ((reczne(k).platformy || {})[p] || {}).opis;
    const film = k.wideo ? reczne(k).pobierz || `/api/marketing/klip/${encodeURIComponent(k.id)}/wideo?pobierz=1` : null;
    if (s === "wrzucone") return [];
    return [film ? plik(film, "pobierz", "Film") : null, film && plan.bez_muzyki ? plik(plan.bez_muzyki, "pobierz", "Film bez muzyki") : null,
      film && plan.okladka_plik ? plik(plan.okladka_plik, "obraz", "Okładka") : null,
      opis ? guzik("", "kopiuj", "Kopiuj opis", () => skopiuj(opis, "Opis")) : null,
      plan.komentarz ? guzik("", "komentarz", "Kopiuj komentarz", () => skopiuj(plan.komentarz, "Komentarz")) : null].filter(Boolean);
  }

  function decyzje(k, s) {
    if (!moze || s === "wrzucone") return [];
    return [["gotowe", "spoznione", "sprawdz"].includes(s) ? guzik("sukces", "ok", "Wrzucone", () => wrzucone(k)) : null,
      ["spoznione", "sprawdz"].includes(s) && (k.platformy || []).length > 1 ? guzik("cichy", "krzyzyk", "Tu nie wrzucamy", () => wyslij(k, "", { platformy: k.platformy.filter((x) => x !== p) }, `Pominięte na ${NAZWY[p]}`)) : null,
      dalejEdytowalny(k) ? guzik("cichy", "kalendarz", k.termin ? "Zmień termin" : "Ustaw termin", () => zmienTermin(k)) : null].filter(Boolean);
  }

  const naWierzchu = (s) => s === "spoznione" || s === "sprawdz";   // te posty wymagają kliknięcia, więc bez rozwijania

  const rzad = (guziki) => (guziki.length ? el("div", { class: "mkt-plan-przyciski" }, guziki) : null);

  function wiecej(k, s, glowny) {
    const plan = szczegoly(k) || {};
    const r = (reczne(k).platformy || {})[p] || {};
    const pliki = glowny ? [] : doWgrania(k, s);
    const zmiany = glowny || naWierzchu(s) ? [] : decyzje(k, s);
    if (!pliki.length && !zmiany.length && !r.opis && !plan.komentarz) return null;
    const d = el("details", { class: "mkt-plan-wiecej", open: otwarte.has(k.id) },
      el("summary", null, s === "wrzucone" ? "Opis" : glowny ? "Opis i kroki" : k.wideo ? "Film, opis i kroki" : "Szczegóły"),
      rzad(pliki),
      r.opis ? el("pre", { class: "mkt-opis-platformy" }, r.opis) : null,
      plan.komentarz ? el("p", null, el("strong", null, "Do przypięcia: "), plan.komentarz) : null,
      k.wideo && s !== "wrzucone" && r.kroki ? el("ol", { class: "mkt-plan-kroki" }, r.kroki.map((t) => el("li", null, t))) : null,
      rzad(zmiany));
    d.addEventListener("toggle", () => (d.open ? otwarte.add(k.id) : otwarte.delete(k.id)));
    return d;
  }

  function post({ k, s, t }, { zDniem = false, glowny = false } = {}) {
    const plan = szczegoly(k) || {};
    const aktywny = !["wrzucone", "sprawdz"].includes(s);
    return el("article", { class: "mkt-plan-post stan-" + s + (glowny ? " glowny" : "") }, obraz(k, s),
      el("div", { class: "mkt-plan-tresc" },
        el("div", { class: "mkt-plan-gora" },
          t ? el("strong", { class: "mkt-plan-godzina" }, (zDniem ? new Date(t).toLocaleDateString("pl-PL", { day: "numeric", month: "short" }) + ", " : "") + godzina(t)) : null,
          glowny && t ? el("span", { class: "cichy-tekst" }, zaIle(t)) : null, chip(s)),
        el("h3", null, el("a", { href: "#/marketing?klip=" + encodeURIComponent(k.id) }, skroc(k.tytul, 90))),
        el("p", { class: "mkt-plan-pod" }, [plan.tor, drugaPlatforma(k)].filter(Boolean).join(" · ")),
        plan.pomysl && plan.tor && aktywny && (glowny || !k.wideo) ? el("p", { class: "mkt-plan-opis" }, plan.pomysl) : null,
        s === "robi" ? postep(k) : null,
        plan.czeka_na && aktywny ? el("p", { class: "mkt-uwaga" }, ikona("zegar"), "Czeka na: " + plan.czeka_na) : null,
        p === "instagram" && plan.dzwiek_instagram && aktywny && k.wideo && (glowny || plan.bez_muzyki) ? el("p", { class: "mkt-plan-rada" }, ikona("glos"), plan.dzwiek_instagram) : null,
        plan.rada && aktywny ? el("p", { class: "mkt-plan-rada" }, ikona("zarowka"), plan.rada) : null,
        glowny ? rzad([...doWgrania(k, s), ...decyzje(k, s)]) : naWierzchu(s) ? rzad(decyzje(k, s)) : null,
        wiecej(k, s, glowny)));
  }

  const przelacznik = el("div", { class: "mkt-plan-przelacznik", role: "group", "aria-label": "Platforma" }, Object.keys(NAZWY).map((x) =>
    el("button", { type: "button", class: x === p ? "wybrany" : "", "aria-pressed": String(x === p), onclick: () => ustawPlatforme(x) }, NAZWY[x])));

  const dzis = w.dni[0].posty;
  const naZapas = [...w.dni.slice(1).flatMap((d) => d.posty), ...w.zapas].filter((x) => x.s === "gotowe").length;
  const licznik = (n, nazwa, kolor) => el("div", { class: "mkt-plan-licznik " + kolor }, el("strong", null, String(n)), el("span", null, nazwa));

  const dniEl = w.dni.map((d) => {
    const n = nazwaDnia(d.dzien, teraz);
    const posty = d.posty.filter((x) => x !== w.nastepny);
    const tylkoNastepny = d.posty.length && !posty.length;
    return el("div", { class: "mkt-plan-dzien" + (d.posty.length ? "" : " pusty") },
      el("h3", { class: "mkt-plan-data" }, n.slowo, n.reszta ? el("span", null, n.reszta) : null),
      posty.length ? el("div", { class: "mkt-plan-posty" }, posty.map((x) => post(x)))
        : el("p", { class: "cichy-tekst" }, tylkoNastepny ? "Tylko następny post (wyżej)." : "Wolny dzień, nic nie zaplanowano."));
  });

  const czesc = (tytul, wpisy, opcje = {}) => (wpisy.length ? el("div", { class: "mkt-plan-czesc" }, el("h3", { class: "mkt-plan-data" }, tytul, opcje.opis ? el("span", null, opcje.opis) : null),
    el("div", { class: "mkt-plan-posty" }, wpisy.map((x) => post(x, { zDniem: true })))) : null);

  const zwijane = (id, tytul, wpisy) => (wpisy.length ? el("details", { class: "mkt-plan-wrzucone", open: otwarte.has(id),
    ontoggle: (e) => { if (e.target.dataset.id === id) (e.target.open ? otwarte.add(id) : otwarte.delete(id)); }, dataset: { id } },
    el("summary", null, `${tytul} (${wpisy.length})`), el("div", { class: "mkt-plan-posty" }, wpisy.map((x) => post(x, { zDniem: true })))) : null);

  return el("section", { class: "mkt-plan", "aria-label": "Harmonogram postów" },
    el("div", { class: "mkt-plan-nagl" }, el("h2", null, ikona("kalendarz"), "Harmonogram postów"), przelacznik),
    el("div", { class: "mkt-plan-liczniki" }, licznik(dzis.filter((x) => x.s !== "wrzucone").length, "dziś do wrzucenia", "zloto"),
      licznik(w.robi.length, "robi się", "niebieski"), licznik(naZapas, "gotowe na zapas", "zielen"), licznik(w.odhaczyc.length, "do odhaczenia", "szary")),
    dane.plan ? null : el("p", { class: "mkt-uwaga" }, ikona("info"), "Opisy, dźwięk i postęp produkcji pokażą się po ponownym uruchomieniu panelu."),
    w.nastepny ? el("div", { class: "mkt-plan-czesc" }, el("h3", { class: "mkt-plan-data" }, "Następny post"), post(w.nastepny, { glowny: true, zDniem: pocztekDnia(w.nastepny.t) !== pocztekDnia(teraz) })) : null,
    el("div", { class: "mkt-plan-dni" }, dniEl),
    czesc("Do odhaczenia", w.odhaczyc, { opis: `Są już na ${NAZWY[p]}? Kliknij „Wrzucone”.` }),
    czesc("Czekają na decyzję", w.decyzje),
    zwijane("_zapas", "Gotowe, bez daty", w.zapas), zwijane("_wrzucone", "Wrzucone w ostatnich dniach", w.wrzucone));
}
