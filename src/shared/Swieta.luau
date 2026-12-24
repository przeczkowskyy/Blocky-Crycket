--[[
	Swieta — ustawienia świątecznego wydarzenia (Karol 24.12.2026, D-335): śnieg, choinka w mieście, czapki Mikołaja
	na postaciach. Sam wygląd: nic nie daje, nie zmienia walki, cen ani zapisu gracza.

	Wydarzenie wyłącza się samo po KONIEC (czas serwera Roblox, więc zegar gracza nie ma znaczenia).
	Wyłączenie od ręki: WLACZONE = false. Używa: src/client/SwietaClient.client.luau, SwietaModele.luau.
]]
local S = {}

S.WLACZONE = true
S.POCZATEK = 1798070400 -- 24.12.2026 00:00 UTC
S.KONIEC = 1799280000 -- 7.01.2027 00:00 UTC (ostatni dzień: 6 stycznia, Trzech Króli)

-- choinka stoi na placu miasta: na prawo od miejsca startu, poza drogą do kowala, portalu i bramy do Lasu
S.CHOINKA = Vector3.new(1010, 0, -684)
S.CHOINKA_OBROT = 20
S.CHOINKA_WIDAC = 420 -- dalej od niej (w studach) choinka jest schowana

-- śnieg: płatki na sekundę na komputerze; telefon i niska jakość grafiki dostają ułamek
S.SNIEG = {
	duze = 38,
	male = 115,
	telefon = 0.5,
	niska = 0.4,
	walka = 0.35, -- w walce pada słabiej, żeby nie zasłaniać ciosów
	pole = 64, -- bok kwadratu nad graczem, z którego pada
	wysoko = 27,
}

function S.czynne(teraz: number?): boolean
	local t = teraz or workspace:GetServerTimeNow()
	return S.WLACZONE and t >= S.POCZATEK and t < S.KONIEC
end

--[[ Ile śniegu w tym miejscu (0–1): kraje i miasto leżą w pasie z = −1100…−300, areny walki przy x < −2500,
	reszta (wybór klasy, scenki w chmurach) to wnętrza bez śniegu. ]]
function S.ileSniegu(p: Vector3): number
	if p.X > 850 and p.X < 3400 and p.Z > -1100 and p.Z < -300 then
		return 1
	elseif p.X < -2500 and p.Z > 2000 then
		return S.SNIEG.walka
	end
	return 0
end

return S
