-- Lewy but z prawego: odbicie w X (wierzchołki i kolejność w trójkątach). Wynik jest pamiętany, więc Modele buduje kształt tylko raz.
-- local lewy = Lustro(require(Modele.Buty.but01)); Modele.nowy(lewy, 1)
local pamiec = setmetatable({}, { __mode = "k" })
return function(dane)
	local l = pamiec[dane]
	if l then return l end
	l = { barwy = dane.barwy, przesun = dane.przesun, siatki = {} }
	for i, s in dane.siatki do
		local v, t = table.clone(s.v), table.clone(s.t)
		for k = 1, #v, 3 do v[k] = -v[k] end
		for k = 1, #t, 4 do t[k + 1], t[k + 2] = t[k + 2], t[k + 1] end
		l.siatki[i] = { kosc = s.kosc, neon = s.neon, v = v, t = t }
	end
	pamiec[dane] = l
	return l
end
