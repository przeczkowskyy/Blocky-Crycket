--!strict
--[[
	OpisPetow — krótki opis tego, co daje pet: wspólny dla okna petów (OknoPetow.server.luau) i karty szans nad jajkiem
	(JajkoKorowe.server.luau). Karol 2.01.2027 (zadanie: uwagi graczy): przy jajku ma być ten sam opis co w oknie petów,
	więc funkcja przeszła tu bez zmian z OknoPetow.server.luau.

	premia(P, krotki?, wiez?) → „+5% STR”, „+10% fish & XP from fights”; "" = pet bez liczbowej premii
	  P = wpis peta z danych (Moduly/DanePetow), krotki = bez „from fights”, wiez = PET BOND gracza (%)
]]
local OpisPetow = {}

-- Karol 18.12 (zgłoszenie z testu: „W opisach petów nie widzę, co one dają. Ukryj na razie ten Bonus »Fire« i tak dalej”):
-- okno pokazuje tylko liczby z premii peta (procent statystyki, Rybki i XP z walk), skróty statystyk jak na kartach
-- przedmiotów (D-252). Nazwy żywiołów (Fire, Light, Venom, Crystal) i ich efekty w walce na razie nie trafiają do okna;
-- pet bez liczbowej premii ma pusty opis (klient pisze wtedy, że zarabia Rybki w zagrodzie)
local SKROTY_STATYSTYK = { { "Strength", "STR" }, { "Constitution", "CON" }, { "Intelligence", "INT" },
	{ "Dexterity", "DEX" }, { "Luck", "LUCK" }, { "Armor", "ARM" } }
local function procent(v: number): string
	local p = v * 100
	return if math.abs(p - math.floor(p + 0.5)) < 0.01 then tostring(math.floor(p + 0.5)) else string.format("%.1f", p)
end
-- wiez = PET BOND z drzewka (% mocniejsze premie petów) — opis mówi to, co pet naprawdę daje
function OpisPetow.premia(P: any, krotki: boolean?, wiez: number?): string
	local W = 1 + (wiez or 0) / 100
	local m = type(P) == "table" and type(P.skill) == "table" and P.skill.mod or nil
	if type(m) ~= "table" then
		return ""
	end
	local czesci = {}
	local pr = if type(m.procent) == "table" then m.procent else {}
	-- D-332: te same procenty wszystkich statystyk (Prism Pegasus) jako jeden napis
	local wspolny = pr[SKROTY_STATYSTYK[1][1]]
	for _, s in SKROTY_STATYSTYK do
		if pr[s[1]] ~= wspolny then
			wspolny = nil
		end
	end
	if type(wspolny) == "number" and wspolny > 0 then
		table.insert(czesci, "+" .. procent(wspolny * W) .. "% ALL STATS")
		pr = {}
	end
	for _, s in SKROTY_STATYSTYK do
		local v = pr[s[1]]
		if type(v) == "number" and v > 0 then
			table.insert(czesci, "+" .. procent(v * W) .. "% " .. s[2])
		end
	end
	-- krotki (pas TEAM BONUS — jedna linijka na telefonie): bez „from fights”
	local skad = if krotki then "" else " from fights"
	local lup = if type(m.lup) == "table" then m.lup else {}
	local z = if type(lup.zloto) == "number" then lup.zloto * W else 0
	local x = if type(lup.doswiadczenie) == "number" then lup.doswiadczenie * W else 0
	if z > 0 and z == x then
		table.insert(czesci, "+" .. procent(z) .. "% fish & XP" .. skad)
	else
		if z > 0 then
			table.insert(czesci, "+" .. procent(z) .. "% fish" .. skad)
		end
		if x > 0 then
			table.insert(czesci, "+" .. procent(x) .. "% XP" .. skad)
		end
	end
	return table.concat(czesci, ", ")
end

return OpisPetow
