-- Wspólne miejsca pojedynku, takie same dla każdej pary strzał + obrona.
-- Układ bramki BRAMA: +X w prawo na ekranie wzdłuż bramki, +Y w górę, +Z z bramki ku strzelcowi. Kamera patrzy od +Z świata.
local L = require(script.Parent.Klocki)
local Kot = require(script.Parent.Kot)
local Bramka = require(script.Parent.Bramka)
local StylObrony = require(script.Parent.StylObrony)
local Czas = require(script.Parent.Czas)
local PROSTO = if Czas.SZYBKO then StylObrony.SZYBKO[if Czas.GOL then "GOL" else "OBRONA"] else nil -- zwykły strzał kontra zwykły bramkarz: własne miejsca
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local U = {}
U.KAMERA = { V3(1.0, 5.6, 24.5), V3(1.4, 5.3, 0), 43 }
U.RP = 0.90 -- promień piłki
U.B0 = V3(-5.2, U.RP + 0.12, 3.2) -- piłka u strzelca w chwili kopnięcia
U.BRAMA = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Vector3.yAxis)
U.HIT = if PROSTO and PROSTO.HIT then V3(PROSTO.HIT.X, PROSTO.HIT.Y, Bramka.tyl(PROSTO.HIT.Y)) else V3(0.3, 3.9, Bramka.tyl(3.9)) -- punkt w siatce, w układzie bramki
U.T = U.BRAMA * (U.HIT + V3(0, 0, U.RP)) -- piłka w siatce
U.F = V3(U.T.X - U.B0.X, 0, U.T.Z - U.B0.Z).Unit -- kierunek strzału
U.R = V3(-U.F.Z, 0, U.F.X)
U.O = V3(U.B0.X, 0, U.B0.Z) - U.R * (0.3 * Kot.SKALA) -- tu stoi strzelec: prawa łapa trafia w środek piłki
U.STOI = U.BRAMA * CF(0.5, 0, 0) -- układ bramkarza (jego klucze stoją przy x = 2)
U.PK = U.BRAMA * (if PROSTO then PROSTO.PK else StylObrony.PK) -- tu piłka wbija się w obronę (środek piłki od KON do końca siłowania)
-- TYTAN stoi za bramką: środek podstawy tułowia i wymiary w układzie bramki; głowa ma się mieścić w kadrze, księżyc i piłka mają zostać widoczne
U.TYTAN = { stoi = V3(1.2, 0, -5.0), tulow = V3(8.2, 6.4, 4.6), glowa = V3(7.2, 4.8, 4.6), lapa = V3(2.9, 2.9, 2.9) }
U.PUDLO = { stoi = V3(0.6, 0, 2.6), bryla = V3(8.6, 5.4, 5.2) } -- pudło po obronie, przed bramką: środek podstawy i wymiary
U.WLOCZKA = { -- barwy strzelca (świecą dodawaniem na wstęgach)
	biel = RGB(255, 236, 252), jasny = RGB(255, 150, 232), roz = RGB(255, 74, 196), mag = RGB(214, 30, 158), lila = RGB(176, 96, 255), fiolet = RGB(112, 44, 214), blekit = RGB(76, 126, 255), gwiazda = RGB(255, 226, 206),
}
U.KARTON = { -- barwy bramkarza (materiał matowy, światło rysowane w wierzchołkach)
	jasny = RGB(214, 164, 108), sredni = RGB(186, 134, 82), ciemny = RGB(142, 96, 56), rant = RGB(104, 66, 38), tasma = RGB(236, 214, 172), mieta = RGB(96, 255, 200), mietaJasna = RGB(206, 255, 236), marker = RGB(44, 30, 28),
}
U.TG = math.tan(math.rad(U.KAMERA[3] / 2))
U.KAM = CFrame.lookAt(U.KAMERA[1], U.KAMERA[2])

-- Łapa na planszy w starciu: zwraca CFrame i wielkość (połowa wysokości dłoni w studach). Obie strony liczą tak samo, więc łapy spotykają się na krawędzi.
-- Układ łapy: +Y ku czubkom palców, wewnętrzna strona dłoni ku krawędzi. s: −1 włóczka, +1 karton; uk daje Starcie, kcf to kamera.
function U.lapaNaPlanszy(s, t, uk, kcf, Czas)
	local wj = 1 - L.udzial(Czas.WALKA - 0.42, Czas.WALKA, t) ^ 2 -- wpadają z obu stron i zderzają się na krawędzi
	local n = uk.walka * (0.010 * math.sin(t * 43) + 0.007 * math.sin(t * 71 + 1))
	local e = math.max(0, t - Czas.WALKA)
	local odb = 0.10 * math.exp(-7 * e) * math.sin(26 * e)
	local x = (if s < 0 then uk.eA else uk.eB) + s * (0.36 * uk.ks + 1.7 * wj + odb) + n
	local cf = CF(uk.M(x, 0.33 - s * n, 4.7 + 2.4 * wj ^ 0.6)) * kcf.Rotation * CFrame.Angles(0, math.rad(-40 * s), 0) * CFrame.Angles(math.rad(4 + 5 * uk.zryw), 0, math.rad(7 * s + 2 * math.sin(t * 5 + s)))
	return cf, 0.94 * uk.ks, t > Czas.WALKA - 0.42 and t < Czas.PEK
end
return U
