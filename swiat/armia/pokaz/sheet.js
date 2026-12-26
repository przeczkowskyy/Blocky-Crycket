// Arkusz „O pomyśle”: lista do obejrzenia po dotknięciu i krótki opis gry. Pisany po polsku, nazwy w grze po angielsku.
const KOT = [
  ['wchodzi do każdego pudła', 'tak zdobywasz koty'],
  ['zrzuca rzeczy z półki', 'tak zdobywasz przedmioty'],
  ['pluje kłaczkiem', 'kot, który strzela z daleka'],
  ['mruczy', 'kot, który leczy'],
  ['ugniata koc', 'trzy takie same koty łączysz w mocniejszego'],
  ['rano przynosi „prezent”', 'nagroda, po którą wracasz następnego dnia'],
  ['ma dziewięć żyć', 'dziewięć odrodzeń, każde z premią na stałe'],
  ['o trzeciej w nocy dostaje głupawki', 'superatak całej armii'],
  ['nie znosi odkurzacza, wody i ogórków', 'to są twoi przeciwnicy i ich sztuczki'],
];
const DZIALY = [
  ['Głębia', ['Do walki bierzesz pięć kotów. Przed bazą widać, jakie ma sztuczki.', 'Zwykły kot bywa lepszy od rzadkiego. Bucket Cat nie widzi lasera, śpiący Loaf Cat nie boi się ogórka, Umbrella Cat zasłania wszystkich przed wodą, a Long Cat dosięga klamki.', 'Swoim kotem biegasz po polu i decydujesz, kogo wysłać, kiedy i którą drogą.']],
  ['Do zdobycia i ulepszania', ['Około 40 kotów. Każdy w wersji zwykłej, złotej i błyszczącej, z pięcioma gwiazdkami i poziomami.', 'Około 24 przedmiotów, które zmieniają sposób gry, a nie tylko liczby.', 'Trzy pomieszczenia po dziesięć baz, każde z własnym bossem.', 'Zbiornik Króla to księga kolekcji: widać w nim, ilu kotów jeszcze brakuje.']],
  ['Po co wracać jutro', ['Wieczorem wysyłasz trzy koty na noc. Rano wracają z prezentem, a im dłużej ich nie było, tym jest większy. Pierwszy poranek zawsze daje coś dobrego.', 'Codziennie inna baza dnia, z inną sztuczką.', 'O pełnej godzinie cały serwer otwiera jedno pudło wielkości pokoju.']],
  ['Zarobek', ['Koty z pudeł można wygrać grą albo kupić losowanie za Robuxy. Szansę w procentach widać przed zakupem.', 'Bez losowania: kot tygodnia, pakiet startowy, karnety i przepustka sezonu.', 'Płatne losowania mają wyłącznik, bo w części krajów Roblox każe je ukrywać.']],
  ['Co tu jest prawdziwe, a co nie', ['To pokaz w przeglądarce, a nie gra w Robloxie. Te same ruchy zrobimy na szkielecie naszego kota, ale światło i cienie będą prostsze.', 'Z naszej pierwszej gry pochodzi tylko sam kot i jego ruch. Świat, przeciwnicy, stroje i ekrany są nowe.', 'Dźwięki są robocze i do wymiany.', 'Pierwsze sześć otwarć jest ustawionych, żeby pokazać różne stopnie. Potem losuje prawdziwa tabela. Wybór z listy pomija losowanie.', 'Szanse, liczby kotów i ceny to propozycje do oceny.']],
];
export function sheet(root, CATS, ITEMS, TIERS, on) {
  const el = (t, o = {}, ...k) => { const n = document.createElement(t); for (const a in o) a === 'on' ? n.addEventListener('click', o[a]) : a === 'c' ? n.className = o[a] : a === 'style' ? n.style.cssText = o[a] : n.setAttribute(a, o[a]); n.append(...k); return n; };
  const list = T => el('ul', { c: 'cats' }, ...T.map(c => el('li', {}, el('button', { type: 'button', style: `--c:${c.color === '#FFFFFF' ? TIERS[c.tier].sign : c.color}`, on: () => on.show(c) }, el('b', {}, c.name), el('span', { c: 'o' }, `${c.odds} · ${c.pct}`), el('small', {}, `${c.pl} ${c.role}.`)))));
  root.append(
    el('div', { c: 'bar' }, el('h1', { id: 'sh' }, 'Kocia armia'), el('button', { type: 'button', c: 'x', on: on.close }, 'Zamknij')),
    el('p', { c: 'lead' }, 'Król Odkurzacz zabrał ci wszystkie koty. Zbierasz nową armię i odbijasz je pokój po pokoju.'),
    el('div', { c: 'row' }, el('button', { type: 'button', on: on.start }, 'Od początku'), el('button', { type: 'button', on: on.box }, 'Prosto do pudeł')),
    el('h2', {}, 'Koty z pudeł'),
    el('p', {}, 'Dotknij, żeby obejrzeć wejście. Im rzadszy kot, tym większą zasadę łamie: zwykły nie chce wyjść z pudła, najrzadszy zjada przyciski z ekranu.'),
    list(CATS),
    el('h2', {}, 'Przedmioty z półki'),
    el('p', {}, 'Kot patrzy ci w oczy i spycha wazon. Jeśli wazon nie spadł, szansa rośnie.'),
    list(ITEMS),
    el('h2', {}, 'Każda mechanika to coś, co koty naprawdę robią'),
    el('dl', { c: 'two' }, ...KOT.map(([a, b]) => el('div', {}, el('dt', {}, 'Kot ' + a), el('dd', {}, b)))),
    ...DZIALY.flatMap(([t, l]) => [el('h2', {}, t), el('ul', {}, ...l.map(x => el('li', {}, x)))]),
  );
}
