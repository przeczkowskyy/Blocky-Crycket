-- Miejsca na boisku w jego układzie: bramka stoi przy −Z, gracz zaczyna przy +Z. Bramka boiska stoi dokładnie tam, gdzie
-- bramka pojedynku (U.BRAMA w Wspolne/Uklad.luau), więc skille grają prosto na boisku.
local V3 = Vector3.new
return {
	CF = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Vector3.yAxis) * CFrame.new(0, 0, 33),
	SZER = 26, DL = 34, -- połowa szerokości i długości pola gry
	BRAMKA = CFrame.new(0, 0, -33), -- +Z wychodzi z bramki w stronę boiska
	START = V3(-7, 0, 13), -- gracz
	PILKA = V3(0, 0.9, 6), -- piłka na środku
	RP = 0.90, -- promień piłki, taki sam jak w pojedynkach
}
