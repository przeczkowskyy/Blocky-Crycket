// Marketing: studio marketingowe — kolejka klipów na TikToka i Instagram (dane: bc/marketing.py, media poza repo).
//
// Dwa ekrany (adres #/marketing[?klip=<id>]):
// - lista: harmonogram postów (marketing_plan.js), pod nim stan Postiz (klucz, konta), budżet kredytów Higgsfield w tygodniu, filtry stanów, kafelki klipów 9:16;
// - karta klipu: odtwarzacz, opis i hashtagi, termin, platformy, tryb TikToka (auto / szkic z popularnym dźwiękiem),
//   etykieta AI (zablokowana, gdy klip ma postać AI — D-126), edytor muzyki (biblioteka, wgranie utworu, start, głośność,
//   ściszanie pod głosem), hak i napisy, „Zmontuj ponownie”, audio Instagrama z Postiz, „Akceptuję i zaplanuj”.
// Zmienia i akceptuje tylko decydent (klucz lokalny albo klucz zatwierdzania); reszta ogląda.

import { el, zamien, ikona, pusty, stanBledu, ladowanie, toast, arkusz, czasTemu, skroc, kopiuj } from "../wspolne/ui.js";
import { harmonogram } from "./marketing_plan.js";

const CSS = new URL("./marketing.css", import.meta.url).href;
const enc = encodeURIComponent;
const FILTRY = [
  { id: "czeka", tekst: "Do akceptacji", stany: ["do_akceptacji", "do_poprawy", "montaz", "blad"] },
  { id: "powstaje", tekst: "Powstają", stany: ["pomysl", "produkcja"] },
  { id: "plan", tekst: "Zaplanowane", stany: ["wysylanie", "zaplanowany"] },
  { id: "pub", tekst: "Opublikowane", stany: ["opublikowany"] },
  { id: "odrz", tekst: "Odrzucone", stany: ["odrzucony"] },
  { id: "wszystkie", tekst: "Wszystkie", stany: null },
];
const KOLOR_STANU = { pomysl: "szary", produkcja: "niebieski", montaz: "niebieski", do_akceptacji: "zloto", do_poprawy: "czerwien", wysylanie: "niebieski",
  zaplanowany: "fiolet", opublikowany: "zielen", odrzucony: "szary", blad: "czerwien" };
const NAZWY_PLATFORM = { tiktok: "TikTok", instagram: "Instagram" };
const POLA_WYNIKOW = [["wyswietlenia", "Wyświetlenia"], ["polubienia", "Polubienia"], ["komentarze", "Komentarze"],
  ["udostepnienia", "Udostępnienia"], ["zapisy", "Zapisy"], ["obserwujacy", "Nowi obserwujący"]];
const OSTRZEZENIE_MUZYKI = "Popularna piosenka wmontowana w plik — także przerobiona — nadal jest cudzym utworem: TikTok i "
  + "Instagram mogą ją rozpoznać i wyciszyć albo zdjąć film. Pewniej: audio Instagrama (niżej) i szkic TikToka z dźwiękiem "
  + "z aplikacji. Do pliku wmontowuj utwory, do których masz prawa.";

function dolaczStyl() {
  if (![...document.querySelectorAll("link[rel=stylesheet]")].some((l) => l.href === CSS)) {
    document.head.append(el("link", { rel: "stylesheet", href: CSS }));
  }
}

function chipStanu(k) {
  return el("span", { class: "chip " + (KOLOR_STANU[k.stan] || "szary") }, k.stan_opis || k.stan);
}

function dataLokalna(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  if (isNaN(d)) return "";
  const p = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}`;
}

function terminTekst(iso) {
  if (!iso) return "bez terminu";
  const d = new Date(iso);
  if (isNaN(d)) return iso;
  return d.toLocaleString("pl-PL", { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

function wyswietlenia(k) {
  const czesci = [];
  for (const [p, m] of Object.entries(k.wyniki || {})) {
    const klucz = Object.keys(m).find((x) => /views|impressions|plays|wyświetl/i.test(x));
    if (klucz) czesci.push(`${NAZWY_PLATFORM[p] || p}: ${Math.round(Number(m[klucz]) || 0).toLocaleString("pl-PL")}`);
  }
  return czesci.join(" · ");
}

export default {
  id: "marketing",
  tytul: "Marketing",
  ikona: "rakieta",
  kolejnosc: 27,
  utworz(ctx) {
    dolaczStyl();
    const korzen = el("div", { class: "widok mkt" });
    let dane = null;
    let filtr = "czeka";
    let biezacy = null;            // id klipu na ekranie karty
    let stop = null;
    let zajety = false;
    let podpis = "";               // co jest narysowane — bez zmian danych nie przerysowujemy (rozwinięte opisy, przewijanie)
    const otwarte = new Set();
    let platforma = localStorage.getItem("bc-mkt-platforma") === "tiktok" ? "tiktok" : "instagram";

    const moze = () => !ctx.statyczny && !!(dane && dane.mozna_zmieniac);

    async function pobierzListe() {
      dane = await ctx.api("/api/marketing");
      const czeka = (dane.liczby && dane.liczby.do_akceptacji) || 0;
      ctx.licznik("marketing", czeka);
      return dane;
    }

    // ------------------------------------------------------------------ lista
    function naglowek() {
      return el("header", { class: "nagl-widoku mkt-nagl" },
        el("div", null, el("h1", null, "Marketing"),
          el("p", { class: "cichy-tekst" }, "Co i kiedy wrzucamy na Instagram i TikToka, co się właśnie robi i cała kolejka filmów.")),
        dane && dane.postiz && dane.postiz.skonfigurowany ? el("button", { class: "przycisk maly", type: "button", onclick: () => odswiezStatusy() }, ikona("odswiez"), el("span", null, "Statusy z Postiz")) : null);
    }

    function kartaPostiz() {
      const p = (dane && dane.postiz) || {};
      if (p.skonfigurowany) {
        return el("div", { class: "mkt-pasek-kafel" }, ikona("ok"), el("div", null, el("strong", null, "Postiz podłączony"),
          moze() ? el("button", { class: "przycisk cichy maly", type: "button", onclick: pokazKonta }, "Konta") : null));
      }
      if (!dane || !dane.lokalny) {
        return el("div", { class: "mkt-pasek-kafel ostrzezenie" }, ikona("ostrzezenie"),
          el("div", null, el("strong", null, "Postiz niepodłączony"), el("span", { class: "cichy-tekst" }, "Klucz wpisuje się przy komputerze z panelem.")));
      }
      const pole = el("input", { class: "pole", type: "password", placeholder: "Klucz API Postiz (Settings → Developers → Public API)", autocomplete: "off" });
      return el("div", { class: "mkt-pasek-kafel ostrzezenie mkt-klucz" }, ikona("klodka"),
        el("form", { class: "mkt-klucz-form", onsubmit: async (e) => {
          e.preventDefault();
          try {
            const w = await ctx.api("/api/marketing/postiz-klucz", { metoda: "POST", cialo: { klucz: pole.value.trim() } });
            pole.value = "";
            if (w.dziala) toast(`Postiz działa — kont: ${(w.konta || []).length}`, "ok");
            else toast("Klucz zapisany, ale Postiz odpowiada: " + w.blad, "blad");
            await odswiez();
          } catch (er) {
            toast(er.message, "blad");
          }
        } }, el("strong", null, "Podłącz Postiz"), el("div", { class: "pole-z-przyciskiem" }, pole,
          el("button", { class: "przycisk glowny maly", type: "submit" }, "Zapisz")),
        el("span", { class: "cichy-tekst" }, "Klucz zostaje tylko na tym komputerze (poza repozytorium).")));
    }

    function kartaBudzetu() {
      const b = (dane && dane.budzet) || { wydane: 0, limit: 100 };
      const proc = Math.min(100, Math.round((b.wydane / (b.limit || 1)) * 100));
      return el("div", { class: "mkt-pasek-kafel" }, ikona("zarowka"),
        el("div", { class: "mkt-budzet" }, el("strong", null, `Higgsfield w tym tygodniu: ${b.wydane} / ${b.limit} kr.`),
          el("div", { class: "pasek" }, el("div", { class: "pasek-wypelnienie" + (proc >= 100 ? " pelny" : ""), style: { width: proc + "%" } })),
          el("span", { class: "cichy-tekst" }, proc >= 100 ? "Limit wykorzystany — dalej tylko po zgodzie Karola." : `Zostało ${b.zostalo} kr. bez pytania.`)));
    }

    function kafelKlipu(k) {
      const obraz = k.miniatura ? el("img", { src: k.miniatura, alt: "", loading: "lazy" })
        : el("div", { class: "mkt-brak-obrazu" }, ikona(k.stan === "montaz" ? "zegar" : "obraz"));
      const wyn = wyswietlenia(k);
      return el("a", { class: "mkt-kafel", href: "#/marketing?klip=" + enc(k.id) },
        el("div", { class: "mkt-kafel-obraz" }, obraz, k.ai ? el("span", { class: "mkt-ai" }, "AI") : null,
          k.czas_s ? el("span", { class: "mkt-czas" }, Math.round(k.czas_s) + " s") : null),
        el("div", { class: "mkt-kafel-tekst" },
          el("strong", null, skroc(k.tytul, 60)),
          el("div", { class: "chipy" }, chipStanu(k), ...(k.platformy || []).map((p) => el("span", { class: "chip" }, NAZWY_PLATFORM[p] || p)),
            k.tiktok_tryb === "szkic" && (k.platformy || []).includes("tiktok") ? el("span", { class: "chip fiolet" }, "TikTok: szkic") : null),
          el("span", { class: "cichy-tekst" }, terminTekst(k.termin)),
          k.tiktok_szkic_do_zrobienia ? el("span", { class: "mkt-uwaga" }, ikona("ostrzezenie"), "Dokończ w aplikacji TikTok: dźwięk + etykieta AI") : null,
          k.wysylka_blad ? el("span", { class: "mkt-uwaga" }, ikona("ostrzezenie"), skroc(k.wysylka_blad, 120)) : null,
          wyn ? el("span", { class: "mkt-wyniki" }, ikona("analityka"), wyn) : null));
    }

    function rysujListe() {
      podpis = podpisDanych();
      const klipy = (dane && dane.klipy) || [];
      const f = FILTRY.find((x) => x.id === filtr) || FILTRY[0];
      const widoczne = f.stany ? klipy.filter((k) => f.stany.includes(k.stan)) : klipy;
      const chipy = el("div", { class: "chipy mkt-filtry" }, FILTRY.map((x) => {
        const n = x.stany ? klipy.filter((k) => x.stany.includes(k.stan)).length : klipy.length;
        return el("button", { class: "chip" + (x.id === filtr ? " wybrany" : ""), type: "button", onclick: () => { filtr = x.id; rysujListe(); } },
          x.tekst, el("span", { class: "chip-licznik" }, String(n)));
      }));
      const siatka = widoczne.length ? el("div", { class: "mkt-siatka" }, widoczne.map(kafelKlipu))
        : pusty(filtr === "czeka" ? "Nic nie czeka na akceptację" : "Pusto",
          "Klipy przygotowuje sesja Claude Code (/marketing) poleceniem panel/narzedzia/marketing.py dodaj.", "rakieta");
      const plan = harmonogram({ ctx, dane: dane || {}, moze: moze(), platforma, odswiez, otwarte,
        ustawPlatforme: (p) => { platforma = p; localStorage.setItem("bc-mkt-platforma", p); rysujListe(); } });
      zamien(korzen, naglowek(), plan, el("h2", { class: "mkt-kolejka-tytul" }, "Wszystkie filmy"),
        el("div", { class: "mkt-pasek" }, kartaPostiz(), kartaBudzetu()), chipy, siatka);
    }

    // treść danych + bieżąca minuta (godziny „za 2 h” i spóźnienia zmieniają się same)
    function podpisDanych() {
      return JSON.stringify(dane) + Math.floor(Date.now() / 60000);
    }

    async function pokazKonta() {
      try {
        const w = await ctx.api("/api/marketing/konta");
        arkusz({ tytul: "Konta w Postiz", tresc: el("div", { class: "lista" },
          (w.konta || []).length ? w.konta.map((k) => el("div", { class: "mkt-konto" },
            k.obraz ? el("img", { src: k.obraz, alt: "" }) : ikona("uzytkownik"),
            el("div", null, el("strong", null, k.nazwa || k.profil || k.id), el("span", { class: "cichy-tekst" }, `${k.typ}${k.profil ? " · @" + k.profil : ""}${k.wylaczone ? " · wyłączone" : ""}`)),
            Object.values(w.wybrane || {}).includes(k.id) ? el("span", { class: "chip zielen" }, "używane") : null))
            : pusty("Brak kont", "Podłącz TikToka i Instagram w Postiz (Add channel).", "uzytkownik")) });
      } catch (e) {
        toast(e.message, "blad");
      }
    }

    async function odswiezStatusy() {
      try {
        const w = await ctx.api("/api/marketing/odswiez", { metoda: "POST", czas: 120000 });
        toast(`Statusy odświeżone (zmienione: ${w.zmienione})`, "ok");
        await odswiez();
      } catch (e) {
        toast(e.message, "blad");
      }
    }

    // ------------------------------------------------------------------ karta klipu
    async function rysujKlip(id, { zachowajFormularz = false, reczne = false } = {}) {
      let k;
      try {
        k = await ctx.api("/api/marketing/klip/" + enc(id));
      } catch (e) {
        zamien(korzen, powrot(), stanBledu(e, "Klip"));
        return;
      }
      if (zachowajFormularz && korzen.querySelector(".mkt-formularz") && korzen.dataset.klip === id) {
        odswiezStanKlipu(k, reczne);
        return;
      }
      korzen.dataset.klip = id;
      let muzyka = { utwory: [] };
      try {
        muzyka = await ctx.api("/api/marketing/muzyka");
      } catch (e) { /* bez biblioteki */ }
      zamien(korzen, powrot(), budujKarte(k, muzyka.utwory || []));
    }

    function powrot() {
      return el("a", { class: "przycisk cichy maly mkt-powrot", href: "#/marketing" }, ikona("wstecz"), el("span", null, "Wszystkie klipy"));
    }

    function odswiezStanKlipu(k, reczne = false) {
      // sekcja ręczna odświeża się tylko po akcji człowieka — ciche odpytywanie nie kasuje wpisanego linku i odhaczeń
      const r = korzen.querySelector(".mkt-reczne-kontener");
      if (r && (reczne || !r.firstChild)) zamien(r, sekcjaReczna(k));
      const s = korzen.querySelector(".mkt-stan-klipu");
      if (s) zamien(s, ...stanKlipu(k));
      const w = korzen.querySelector(".mkt-wideo");
      if (w && k.wideo && w.dataset.src !== k.wideo) {
        w.dataset.src = k.wideo;
        if (k.miniatura) w.poster = k.miniatura;
        w.src = k.wideo;
      }
      const akcje = korzen.querySelector(".mkt-akcje");
      if (akcje) zamien(akcje, ...przyciskiAkcji(k));
    }

    function stanKlipu(k) {
      const m = k.montaz || {};
      return [
        el("div", { class: "chipy" }, chipStanu(k), k.ai ? el("span", { class: "chip fiolet" }, "etykieta AI") : null,
          k.postac ? el("span", { class: "chip" }, "postać: " + k.postac) : null),
        m.stan === "w_toku" ? el("p", { class: "mkt-info" }, el("span", { class: "kreciolek" }), "Montuję klip…") : null,
        m.stan === "blad" ? el("p", { class: "mkt-uwaga" }, ikona("ostrzezenie"), "Montaż nie wyszedł: " + skroc(m.komunikat, 400)) : null,
        k.stan === "wysylanie" ? el("p", { class: "mkt-info" }, el("span", { class: "kreciolek" }), "Wysyłam do Postiz…") : null,
        k.wysylka_blad ? el("p", { class: "mkt-uwaga" }, ikona("ostrzezenie"), k.wysylka_blad) : null,
        k.tiktok_szkic_do_zrobienia ? el("p", { class: "mkt-uwaga" }, ikona("telefon"),
          `TikTok: klip trafi do skrzynki w aplikacji. Dodaj dźwięk „${k.tiktok_dzwiek || "—"}”, zaznacz „AI-generated content” i opublikuj (masz 24 h).`) : null,
        (k.posty || []).length ? el("div", { class: "mkt-posty" }, k.posty.map((p) => el("div", null,
          el("strong", null, NAZWY_PLATFORM[p.platforma] || p.platforma), " ", el("span", { class: "chip" }, p.stan || "?"),
          p.link ? el("a", { href: p.link, target: "_blank", rel: "noopener" }, " otwórz") : null,
          p.blad ? el("span", { class: "mkt-uwaga" }, " " + p.blad) : null))) : null,
        wyswietlenia(k) ? el("p", { class: "mkt-wyniki" }, ikona("analityka"), wyswietlenia(k)) : null,
      ];
    }

    function przyciskiAkcji(k) {
      if (!moze()) return [el("p", { class: "cichy-tekst" }, "Akceptuje Karol albo Paweł (komputer z panelem albo klucz zatwierdzania).")];
      const w = [];
      const edytowalny = ["do_akceptacji", "do_poprawy", "blad", "montaz", "odrzucony"].includes(k.stan);
      if (["do_akceptacji", "do_poprawy"].includes(k.stan)) {
        if (dane && dane.postiz && dane.postiz.skonfigurowany) {
          w.push(el("button", { class: "przycisk sukces", type: "button", disabled: (k.montaz || {}).stan !== "gotowy",
            onclick: () => akcja(k, "akceptuj", null, "Wysyłam do Postiz…") }, ikona("ok"), el("span", null, "Akceptuję i zaplanuj")));
        }
        w.push(el("button", { class: "przycisk", type: "button", onclick: () => zUwaga(k, "do-poprawy", "Co poprawić?") }, ikona("komentarz"), el("span", null, "Do poprawy")));
        w.push(el("button", { class: "przycisk cichy", type: "button", onclick: () => zUwaga(k, "odrzuc", "Dlaczego odrzucasz? (opcjonalnie)", true) }, ikona("krzyzyk"), el("span", null, "Odrzuć")));
      }
      if (k.stan === "zaplanowany") {
        w.push(el("button", { class: "przycisk", type: "button", onclick: () => akcja(k, "wycofaj", null, "Wycofuję z Postiz…") }, ikona("wstecz"), el("span", null, "Wycofaj z harmonogramu")));
      }
      if (k.tiktok_szkic_do_zrobienia) {
        w.push(el("button", { class: "przycisk", type: "button", onclick: () => akcja(k, "szkic-gotowy") }, ikona("ok"), el("span", null, "TikTok dokończony w aplikacji")));
      }
      if (k.stan === "odrzucony") w.push(el("button", { class: "przycisk", type: "button", onclick: () => akcja(k, "przywroc") }, el("span", null, "Przywróć")));
      if (!edytowalny && !w.length) w.push(el("p", { class: "cichy-tekst" }, "Klip jest w Postiz."));
      return w;
    }

    async function akcja(k, nazwa, cialo, komunikat) {
      if (zajety) return;
      zajety = true;
      try {
        if (komunikat) toast(komunikat);
        await ctx.api(`/api/marketing/klip/${enc(k.id)}/${nazwa}`, { metoda: "POST", cialo: cialo || {}, czas: 60000 });
        await rysujKlip(k.id, { zachowajFormularz: true, reczne: true });
      } catch (e) {
        toast(e.message, "blad");
      } finally {
        zajety = false;
      }
    }

    function zUwaga(k, nazwa, pytanie, opcjonalna) {
      const pole = el("textarea", { class: "pole", rows: 3, placeholder: pytanie });
      const ark = arkusz({ tytul: pytanie, tresc: el("form", { class: "formularz", onsubmit: async (e) => {
        e.preventDefault();
        if (!opcjonalna && !pole.value.trim()) return toast("Napisz kilka słów.", "blad");
        ark.zamknij();
        await akcja(k, nazwa, { uwaga: pole.value.trim() });
      } }, pole, el("button", { class: "przycisk glowny", type: "submit" }, "Wyślij")) });
    }

    function sekcjaReczna(k) {
      const r = k.reczne || {};
      const platformy = Object.keys(r.platformy || {});
      if (!platformy.length) return null;
      const mozna = moze();
      const wgrane = new Map((k.posty || []).filter((p) => p.stan === "PUBLISHED").map((p) => [p.platforma, p]));
      return el("section", { class: "karta mkt-reczne" },
        el("h2", { class: "karta-tytul" }, ikona("telefon"), el("span", null, "Wgraj ręcznie")),
        el("p", { class: "cichy-tekst" }, "Otwórz panel na telefonie, pobierz plik i przejdź kroki dla każdej aplikacji. Opis jest gotowy do wklejenia."),
        r.pobierz ? el("a", { class: "przycisk glowny szeroki", href: r.pobierz, download: "" }, ikona("pobierz"), el("span", null, "Pobierz plik"))
          : el("p", { class: "mkt-uwaga" }, ikona("ostrzezenie"), "Klip nie ma jeszcze zmontowanego pliku."),
        platformy.map((p) => {
          const d = r.platformy[p];
          const post = wgrane.get(p);
          const link = el("input", { class: "pole", placeholder: "Link do opublikowanego filmu (możesz wkleić później)", value: (post && post.link) || "", inputmode: "url" });
          const wyniki = (k.wyniki_reczne || {})[p] || {};
          const pola = {};
          const siatka = el("div", { class: "mkt-wyniki-pola" }, POLA_WYNIKOW.map(([id, nazwa]) => {
            pola[id] = el("input", { class: "pole", type: "number", min: 0, inputmode: "numeric", value: wyniki[id] != null ? wyniki[id] : "" });
            return el("label", { class: "mkt-pole" }, el("span", { class: "etykieta" }, nazwa), pola[id]);
          }));
          return el("details", { class: "mkt-platforma", open: !post },
            el("summary", null, el("strong", null, NAZWY_PLATFORM[p] || p), " ",
              post ? el("span", { class: "chip zielen" }, "wgrane") : el("span", { class: "chip zloto" }, "do wgrania"),
              post && post.link ? el("a", { href: post.link, target: "_blank", rel: "noopener" }, " otwórz") : null),
            el("pre", { class: "mkt-opis-platformy" }, d.opis),
            el("button", { class: "przycisk maly", type: "button", onclick: async () => {
              if (await kopiuj(d.opis)) toast("Opis skopiowany", "ok");
              else toast("Nie udało się skopiować — przytrzymaj tekst i skopiuj ręcznie", "blad");
            } }, ikona("kopiuj"), el("span", null, "Kopiuj opis")),
            el("ol", { class: "mkt-kroki" }, d.kroki.map((t) => el("li", null, el("label", null, el("input", { type: "checkbox" }), el("span", null, t))))),
            mozna ? el("div", { class: "pole-z-przyciskiem" }, link,
              el("button", { class: "przycisk sukces maly", type: "button", onclick: () => akcja(k, "opublikowany-recznie", { platforma: p, link: link.value.trim() }) },
                post ? "Zmień link" : "Opublikowane")) : null,
            post ? el("div", { class: "mkt-wyniki-reczne" },
              el("p", { class: "cichy-tekst" }, "Wyniki po 48 godzinach — przepisz liczby z aplikacji:"), siatka,
              mozna ? el("button", { class: "przycisk maly", type: "button", onclick: () => {
                const cialo = { platforma: p };
                for (const [id, pole] of Object.entries(pola)) if (pole.value !== "") cialo[id] = pole.value;
                akcja(k, "wyniki", cialo);
              } }, ikona("analityka"), el("span", null, "Zapisz wyniki")) : null) : null);
        }));
    }

    function budujKarte(k, utwory) {
      const ro = !moze() || !["do_akceptacji", "do_poprawy", "blad", "montaz", "odrzucony"].includes(k.stan);
      const scen = k.scenariusz || {};
      const wideo = k.wideo ? el("video", { class: "mkt-wideo", src: k.wideo, poster: k.miniatura || null, controls: true, playsinline: true, preload: "metadata", dataset: { src: k.wideo } })
        : el("div", { class: "mkt-wideo mkt-brak-obrazu" }, ikona("zegar"), el("span", null, "Brak zmontowanego pliku"));

      // --- pola posta
      const tytul = el("input", { class: "pole", value: k.tytul || "", maxlength: 120, disabled: ro });
      const opis = el("textarea", { class: "pole", rows: 4, maxlength: 2000, disabled: ro }, k.opis || "");
      const tagi = el("input", { class: "pole", value: (k.hashtagi || []).join(" "), disabled: ro, placeholder: "#roblox #robloxgame" });
      const opisTT = el("textarea", { class: "pole", rows: 2, maxlength: 2000, disabled: ro, placeholder: "puste = opis wspólny" }, k.opis_tiktok || "");
      const opisIG = el("textarea", { class: "pole", rows: 3, maxlength: 2000, disabled: ro, placeholder: "puste = opis wspólny" }, k.opis_instagram || "");
      const termin = el("input", { class: "pole", type: "datetime-local", value: dataLokalna(k.termin), disabled: ro });
      const platf = {};
      const platformy = el("div", { class: "chipy" }, ["tiktok", "instagram"].map((p) => {
        platf[p] = el("input", { type: "checkbox", checked: (k.platformy || []).includes(p), disabled: ro });
        return el("label", { class: "mkt-wybor" }, platf[p], NAZWY_PLATFORM[p]);
      }));
      const tryb = el("select", { class: "pole", disabled: ro },
        el("option", { value: "auto", selected: k.tiktok_tryb !== "szkic" }, "Publikuj sam (nasz dźwięk w pliku)"),
        el("option", { value: "szkic", selected: k.tiktok_tryb === "szkic" }, "Szkic w aplikacji (popularny dźwięk TikToka)"));
      const dzwiek = el("input", { class: "pole", value: k.tiktok_dzwiek || "", disabled: ro, placeholder: "Jaki dźwięk dodać w aplikacji (nazwa, link)" });
      const wierszDzwieku = el("div", { class: "mkt-pole", hidden: k.tiktok_tryb !== "szkic" }, el("label", { class: "etykieta" }, "Popularny dźwięk TikToka"), dzwiek);
      tryb.addEventListener("change", () => { wierszDzwieku.hidden = tryb.value !== "szkic"; });
      const ai = el("input", { type: "checkbox", checked: !!k.ai, disabled: ro || !!k.postac });

      // --- audio Instagrama
      let audioIg = k.instagram_audio || null;
      const audioOpis = el("span", { class: "cichy-tekst" });
      const pokazAudio = () => zamien(audioOpis, audioIg ? `Wybrane: ${audioIg.tytul || audioIg.id}${audioIg.wykonawca ? " — " + audioIg.wykonawca : ""}` : "Bez audio z biblioteki Instagrama.");
      pokazAudio();
      const szukajIg = el("input", { class: "pole", placeholder: "Szukaj w audio Instagrama (puste = popularne)", disabled: ro });
      const wynikiIg = el("div", { class: "mkt-audio-lista" });
      const blokIg = el("div", { class: "mkt-pole" }, el("label", { class: "etykieta" }, "Audio Instagrama (licencjonowane, dołącza Postiz)"),
        audioOpis,
        ro ? null : el("div", { class: "pole-z-przyciskiem" }, szukajIg, el("button", { class: "przycisk maly", type: "button", onclick: async () => {
          zamien(wynikiIg, ladowanie("Szukam…"));
          try {
            const w = await ctx.api("/api/marketing/audio-ig?q=" + enc(szukajIg.value.trim()));
            zamien(wynikiIg, (w.utwory || []).length ? w.utwory.slice(0, 12).map((a) => el("button", { type: "button", class: "mkt-audio", onclick: () => {
              audioIg = { id: a.id, tytul: a.tytul, wykonawca: a.wykonawca };
              pokazAudio();
              zamien(wynikiIg);
            } }, a.obraz ? el("img", { src: a.obraz, alt: "" }) : ikona("glos"), el("span", null, el("strong", null, a.tytul || a.id), el("span", { class: "cichy-tekst" }, a.wykonawca || "")),
            a.podglad ? el("audio", { src: a.podglad, controls: true, preload: "none" }) : null)) : el("p", { class: "cichy-tekst" }, "Nic nie znalazłem."));
          } catch (e) {
            zamien(wynikiIg, el("p", { class: "mkt-uwaga" }, e.message));
          }
        } }, ikona("lupa"))),
        ro ? null : el("button", { class: "przycisk cichy maly", type: "button", onclick: () => { audioIg = null; pokazAudio(); } }, "Bez audio Instagrama"),
        wynikiIg);

      // --- muzyka w pliku
      const m = scen.muzyka || {};
      const wyborMuz = el("select", { class: "pole", disabled: ro },
        el("option", { value: "" }, "— bez muzyki w pliku —"),
        utwory.map((u) => el("option", { value: u.nazwa, selected: m.plik && m.plik.endsWith("/" + u.nazwa) }, u.nazwa + (u.zrodlo ? " · " + skroc(u.zrodlo, 40) : ""))));
      const odsluch = el("audio", { controls: true, preload: "none", class: "mkt-odsluch" });
      const ustawOdsluch = () => {
        const u = utwory.find((x) => x.nazwa === wyborMuz.value);
        odsluch.hidden = !u;
        if (u) odsluch.src = u.adres;
      };
      wyborMuz.addEventListener("change", ustawOdsluch);
      const startMuz = el("input", { class: "pole", type: "number", min: 0, step: 0.5, value: m.start || 0, disabled: ro });
      const glosnosc = el("input", { type: "range", min: 0, max: 1.5, step: 0.05, value: m.glosnosc != null ? m.glosnosc : 0.3, disabled: ro });
      const glosTekst = el("span", { class: "cichy-tekst" }, Math.round((m.glosnosc != null ? m.glosnosc : 0.3) * 100) + "%");
      glosnosc.addEventListener("input", () => zamien(glosTekst, Math.round(glosnosc.value * 100) + "%"));
      const sciszanie = el("input", { type: "checkbox", checked: m.sciszanie !== false, disabled: ro });
      const plikMuz = el("input", { type: "file", accept: ".mp3,.wav,.m4a,.aac,.ogg,audio/*", disabled: ro });
      const zrodloMuz = el("input", { class: "pole", placeholder: "Źródło / prawa (np. „własny remiks”, „Higgsfield”, link do licencji)", disabled: ro });
      const wgraj = el("button", { class: "przycisk maly", type: "button", disabled: ro, onclick: async () => {
        const f = plikMuz.files && plikMuz.files[0];
        if (!f) return toast("Wybierz plik.", "blad");
        try {
          const w = await ctx.apiSurowe(`/api/marketing/muzyka?nazwa=${enc(f.name)}&zrodlo=${enc(zrodloMuz.value.trim())}`, f, f.type || "application/octet-stream");
          const lista = await ctx.api("/api/marketing/muzyka");
          utwory.splice(0, utwory.length, ...(lista.utwory || []));
          zamien(wyborMuz, el("option", { value: "" }, "— bez muzyki w pliku —"), utwory.map((u) => el("option", { value: u.nazwa, selected: u.nazwa === w.nazwa }, u.nazwa)));
          ustawOdsluch();
          toast("Utwór w bibliotece: " + w.nazwa, "ok");
        } catch (e) {
          toast(e.message, "blad");
        }
      } }, ikona("wypchnij"), el("span", null, "Wgraj"));
      ustawOdsluch();

      // --- hak i napisy
      const hak = el("input", { class: "pole", value: (scen.hak && scen.hak.tekst) || "", maxlength: 200, disabled: ro, placeholder: "Tekst na pierwsze 2–3 s (hak)" });
      const hakDo = el("input", { class: "pole mkt-liczba", type: "number", min: 0.5, step: 0.5, value: (scen.hak && scen.hak.do) || 2.5, disabled: ro });
      const listaNapisow = el("div", { class: "mkt-napisy" });
      const dodajNapis = (n = { od: 0, do: 2, tekst: "" }) => {
        const wiersz = el("div", { class: "mkt-napis" },
          el("input", { class: "pole mkt-liczba", type: "number", step: 0.1, min: 0, value: n.od, disabled: ro, "aria-label": "od (s)" }),
          el("input", { class: "pole mkt-liczba", type: "number", step: 0.1, min: 0, value: n.do, disabled: ro, "aria-label": "do (s)" }),
          el("input", { class: "pole", value: n.tekst, maxlength: 120, disabled: ro, placeholder: "NO WAY!" }),
          ro ? null : el("button", { class: "przycisk cichy maly ikonowy", type: "button", "aria-label": "Usuń", onclick: () => wiersz.remove() }, ikona("kosz")));
        listaNapisow.append(wiersz);
      };
      (scen.napisy || []).forEach(dodajNapis);

      const zbierz = () => ({
        tytul: tytul.value, opis: opis.value, hashtagi: tagi.value, opis_tiktok: opisTT.value, opis_instagram: opisIG.value,
        termin: termin.value ? termin.value.replace("T", " ") : "",
        platformy: Object.keys(platf).filter((p) => platf[p].checked),
        tiktok_tryb: tryb.value, tiktok_dzwiek: dzwiek.value, instagram_audio: audioIg, ai: ai.checked,
        hak: { tekst: hak.value, do: Number(hakDo.value) || 2.5 },
        napisy: [...listaNapisow.querySelectorAll(".mkt-napis")].map((w) => {
          const [o, d, t] = w.querySelectorAll("input");
          return { od: Number(o.value) || 0, do: Number(d.value) || 0, tekst: t.value };
        }),
        muzyka: wyborMuz.value ? { plik: wyborMuz.value, start: Number(startMuz.value) || 0, glosnosc: Number(glosnosc.value), sciszanie: sciszanie.checked } : null,
      });

      async function zapisz(potemMontaz) {
        if (zajety) return;
        zajety = true;
        try {
          await ctx.api("/api/marketing/klip/" + enc(k.id), { metoda: "POST", cialo: zbierz() });
          if (potemMontaz) {
            await ctx.api(`/api/marketing/klip/${enc(k.id)}/przemontuj`, { metoda: "POST" });
            toast("Montuję — podgląd podmieni się sam.", "ok");
          } else toast("Zapisane", "ok");
          await rysujKlip(k.id, { zachowajFormularz: true, reczne: true });
        } catch (e) {
          toast(e.message, "blad");
        } finally {
          zajety = false;
        }
      }

      const pole = (etykieta, ...tresc) => el("div", { class: "mkt-pole" }, el("label", { class: "etykieta" }, etykieta), ...tresc);
      const formularz = el("div", { class: "mkt-formularz" },
        el("section", { class: "karta" }, el("h2", { class: "karta-tytul" }, ikona("notatka"), el("span", null, "Post")),
          pole("Tytuł (w panelu)", tytul),
          pole("Opis posta", opis),
          pole("Hashtagi", tagi),
          pole("Opis tylko na TikToka (krótki, słowo kluczowe na początku)", opisTT),
          pole("Opis tylko na Instagram (hak w pierwszych 125 znakach)", opisIG),
          pole("Termin publikacji", termin),
          pole("Platformy", platformy),
          pole("TikTok", tryb), wierszDzwieku,
          el("label", { class: "mkt-wybor" }, ai, k.postac ? "Etykieta AI — zawsze, bo w klipie jest postać AI (D-126)" : "Etykieta AI platformy"),
          blokIg),
        el("section", { class: "karta" }, el("h2", { class: "karta-tytul" }, ikona("glos"), el("span", null, "Muzyka w pliku")),
          pole("Utwór z biblioteki", wyborMuz, odsluch),
          el("div", { class: "mkt-dwa" }, pole("Start utworu (s)", startMuz), pole("Głośność", el("div", { class: "mkt-suwak" }, glosnosc, glosTekst))),
          el("label", { class: "mkt-wybor" }, sciszanie, "Ściszaj muzykę pod głosem streamera"),
          ro ? null : el("details", { class: "mkt-wgraj" }, el("summary", null, "Wgraj nowy utwór"),
            el("p", { class: "mkt-uwaga" }, ikona("ostrzezenie"), OSTRZEZENIE_MUZYKI),
            plikMuz, zrodloMuz, wgraj)),
        el("section", { class: "karta" }, el("h2", { class: "karta-tytul" }, ikona("komentarz"), el("span", null, "Hak i napisy")),
          el("div", { class: "mkt-dwa" }, pole("Hak", hak), pole("do (s)", hakDo)),
          el("div", { class: "mkt-napisy-nagl cichy-tekst" }, "od (s) · do (s) · tekst"),
          listaNapisow,
          ro ? null : el("button", { class: "przycisk cichy maly", type: "button", onclick: () => dodajNapis() }, ikona("plus"), el("span", null, "Dodaj napis"))),
        ro ? null : el("div", { class: "rzad-przyciskow mkt-zapis" },
          el("button", { class: "przycisk", type: "button", onclick: () => zapisz(false) }, ikona("ok"), el("span", null, "Zapisz")),
          el("button", { class: "przycisk glowny", type: "button", onclick: () => zapisz(true) }, ikona("odswiez"), el("span", null, "Zapisz i zmontuj ponownie"))));

      const uwagi = (k.uwagi || []).length ? el("section", { class: "karta" }, el("h2", { class: "karta-tytul" }, ikona("komentarz"), el("span", null, "Uwagi")),
        k.uwagi.map((u) => el("p", null, el("strong", null, u.kto + ": "), u.tekst, el("span", { class: "cichy-tekst" }, " · " + czasTemu(u.kiedy))))) : null;

      return el("div", { class: "mkt-klip" },
        el("div", { class: "mkt-klip-lewa" }, wideo,
          el("div", { class: "mkt-stan-klipu" }, ...stanKlipu(k)),
          el("div", { class: "rzad-przyciskow mkt-akcje" }, ...przyciskiAkcji(k)),
          el("div", { class: "mkt-reczne-kontener" }, sekcjaReczna(k)),
          k.pomysl ? el("p", { class: "cichy-tekst mkt-pomysl" }, ikona("zarowka"), " ", k.pomysl) : null,
          el("details", { class: "mkt-tresc" }, el("summary", null, "Tak będzie wyglądał opis posta"), el("pre", null, k.tresc_posta || ""))),
        el("div", { class: "mkt-klip-prawa" }, el("h1", { class: "mkt-tytul" }, k.tytul), formularz, uwagi));
    }

    // ------------------------------------------------------------------ cykl życia
    async function odswiez() {
      try {
        await pobierzListe();
        if (!biezacy && (podpis !== podpisDanych() || !korzen.querySelector(".mkt-plan"))) rysujListe();
      } catch (e) {
        if (!biezacy) zamien(korzen, stanBledu(e, "Marketing"));
      }
    }

    return {
      el: korzen,
      async pokaz(params = {}) {
        if (stop) stop();
        biezacy = params.klip || null;
        if (!dane) zamien(korzen, ladowanie());
        if (biezacy) {
          try {
            if (!dane) await pobierzListe();
          } catch (e) { /* karta i tak spróbuje */ }
          await rysujKlip(biezacy);
          stop = ctx.odpytuj(async () => {
            const k = await ctx.api("/api/marketing/klip/" + enc(biezacy));
            odswiezStanKlipu(k);
          }, 5000);
        } else {
          await odswiez();
          stop = ctx.odpytuj(odswiez, 15000);
        }
      },
      ukryj() {
        if (stop) stop();
        stop = null;
      },
    };
  },
};
