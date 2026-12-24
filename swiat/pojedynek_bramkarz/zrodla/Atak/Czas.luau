-- Oś czasu pojedynku w sekundach. Wynik zależy od nazwy modułu w folderze Efekty: „…Gol” albo „…Obrona”.
local gol = script.Parent.Name:find("Gol") ~= nil
local Z = {
	GOL = gol,
	D = 16.0,
	U1 = 3.10, -- kopnięcie
	NS = 1.05, NSK = 2.95, -- pas z nazwą strzelca wjeżdża i zjeżdża
	NB = 2.45, NBK = 4.10, -- pas z nazwą bramkarza: rusza razem z klaśnięciem
	KL = 2.45, -- bramkarz klaszcze rękawicami
	POSAG = 2.62, -- za bramką wyrasta posąg
	WSTAJE = 4.28, -- łapa-ściana wychodzi z posadzki
	KON = 5.00, -- smok uderza w łapę
	S1 = 5.30, S2 = 5.78, -- wjeżdża plansza strzelca, potem bramkarza
	ZD = 6.12, -- plansze zderzają się na środku
	WALKA = 6.58, -- głowa smoka i łapa zderzają się na krawędzi
	LICZ = 6.95, BOJ = 7.35, -- liczby wbijają się i zaczynają maleć
	PEK = 10.35, -- plansza przegranego pęka
}
if gol then
	Z.KR, Z.U2, Z.NAPIS = 10.92, 11.32, 11.72 -- łapa pęka, piłka w siatce, napis GOAL!
	Z.PIEC, Z.ZNIKA, Z.STRZ = 12.35, 13.75, 13.04 -- pieczęć, jej schnięcie, strzepnięcie tuszu
else
	Z.SM, Z.LAP, Z.NAPIS = 11.00, 11.70, 12.02 -- łapa zgniata smoka, parada, napis SAVED!
	Z.RZUT, Z.WRACA = 14.35, 15.20 -- wyrzut i piłka z powrotem przy strzelcu
end
return Z
