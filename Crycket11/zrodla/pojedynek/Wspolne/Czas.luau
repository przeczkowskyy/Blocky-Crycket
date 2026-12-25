-- Oś czasu pojedynku w sekundach. Wynik zależy od nazwy złożonego modułu: „…Gol” albo „…Obrona” (Skladanka.luau).
-- Wspólny dla każdej pary strzał + obrona. Chwile opisane nazwą jednego skilla należą do niego; inne skille ich nie używają.
local gol = script.Parent.Name:find("Gol") ~= nil
local Z = {
	GOL = gol,
	D = 16.0,
	NIT = 0.55, -- strzelec łapie luźną nitkę szalika i ciągnie, nitka zaczyna świecić
	NAWIJA = 1.35, NAWIN = 2.75, -- nitka robi pętlę w powietrzu i owija piłkę; przy NAWIN kłębek jest gotowy
	NS = 1.05, NSK = 2.95, -- pas GALAXY YARN wjeżdża i zjeżdża
	U1 = 3.10, -- kopnięcie
	NB = 2.45, NBK = 4.10, -- pas CARDBOARD TITAN: rusza razem z klaśnięciem
	KL = 2.45, -- bramkarz klaszcze rękawicami i wyrzuca je w górę
	KARTON = 2.62, -- z obu stron nadlatują płaskie arkusze tektury i składają się w pudła
	TYTAN = 4.20, -- tytan stoi złożony za bramką
	OCZY = 4.30, -- zapalają się miętowe oczy, tytan się uśmiecha
	WSTAJE = 4.55, -- tytan rusza łapami do piłki
	KON = 5.00, -- kłębek wbija się między łapy tytana
	S1 = 5.30, S2 = 5.78, -- wjeżdża plansza strzelca, potem bramkarza
	ZD = 6.12, -- plansze zderzają się na środku
	WALKA = 6.58, -- łapa z włóczki i łapa z kartonu zderzają się na krawędzi
	LICZ = 6.95, BOJ = 7.35, -- liczby wbijają się i zaczynają maleć
	PEK = 10.35, -- plansza przegranego pęka, znów widać boisko
}
if gol then
	Z.KR = 10.92 -- nitki zaciskają się na tytanie jak sznurek na paczce i tytan rozpada się na pudła
	Z.U2, Z.NAPIS = 11.32, 11.72 -- piłka w siatce, napis GOAL!
	Z.PUDLO = 12.85 -- ostatnie pudło spada bramkarzowi na głowę
	Z.OTRZ = 13.75 -- bramkarz zrzuca pudło i wyplątuje się z włóczki
	Z.WRACA = 15.00 -- piłka znów u strzelca (ściągnięta na nitce)
else
	Z.SM = 11.00 -- tytan zamyka kłębek w łapach i składa się w jedno wielkie pudło
	Z.WIEKO = 11.40 -- klapy pudła zatrzaskują się, w otworze świecą oczy
	Z.LAP = 11.70 -- piłka wyskakuje górą prosto w rękawice, bramkarz siedzi na pudle
	Z.NAPIS = 12.02 -- napis SAVED!
	Z.RZUT, Z.WRACA = 14.35, 15.20 -- wyrzut i piłka z powrotem przy strzelcu
	Z.ROZKLAD = 14.55 -- pudło rozkłada się na arkusze i odlatuje (koniec najpóźniej 15.70)
end
Z.KAMERA = { 1.6, 2.95, 3.55, 4.45, 5.7, 13.2 } -- ruch kamery (init.luau): za kotkiem, kopnięcie, szczyt przelotu, bramka, siłowanie, spokojny koniec
-- ZWYKŁY STRZAŁ KONTRA ZWYKŁY BRAMKARZ (oba style mają PROSTY = true): cały pojedynek w ok. 4,5 s i bez siłowania.
-- Plansze pokazują siłę obu stron od kopnięcia do uderzenia, potem plansza przegranego od razu pęka.
if require(script.Parent.StylAtaku).PROSTY and require(script.Parent.StylObrony).PROSTY then
	Z.SZYBKO = true
	Z.KL, Z.U1, Z.KON = 0.62, 0.95, 2.35
	Z.WALKA, Z.LICZ, Z.BOJ, Z.PEK = 2.15, 1.50, 2.35, 2.67
	Z.KAMERA = { 0.30, 0.85, 1.30, 1.95, 2.45, 4.60 }
	if gol then
		Z.KR, Z.U2, Z.NAPIS = 2.35, 2.62, 2.88 -- piłka nie zatrzymuje się na rękawicach
		Z.WRACA = 90 -- po golu piłka zostaje przed bramką: zmienia się w kapsułę
		Z.KONIEC = 4.40
	else
		Z.SM, Z.LAP, Z.NAPIS = 2.35, 2.40, 2.85
		Z.RZUT, Z.WRACA = 4.00, 4.70
		Z.KONIEC = 4.90
	end
end
return Z
