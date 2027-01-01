--!strict
--[[
	NagrodyWspolne — wypłata nagrody złożonej z kilku rzeczy (Paweł 1.01.2027: przedmiot i jajko w nagrodach dziennych,
	nagrody tygodniowe rankingu pojedynków). Wołają: NagrodyDzienne i Pojedynki. Tylko serwer.

	daj(gracz, { rybki, diamenty, jajka, przedmiot }, zrodlo) → { ok = true, rybki, diamenty, pety = { { pet, nazwa, nowy } },
	przedmiot = { id, nazwa, rzadkosc, ikona }? } albo { ok = false, powod } — wtedy gracz nie dostał nic.
	- przedmiot = najniższa rzadkość: serwer kuźni (Sygnaly/Sklep „losowy”) losuje rzecz klasy gracza na jego poziom.
	  Pełny plecak → powod = "pelno".
	- jajka = ile STARCANDY EGG: losuje i daje serwer petów (szanse jak w sklepie). Jajko, którego nie dało się dać,
	  zamienia się w Diamenty (JAJKO_W_DIAMENTACH).
	- Rybki i Diamenty: SterowanieSerwera("nagroda") stanu gracza, źródło z D.nagrody.zrodla.
]]
local RS = game:GetService("ReplicatedStorage")
local Sklep = require(RS:WaitForChild("Shared"):WaitForChild("SklepRobuxDane")) :: any

local M = {}
local P = "[NagrodyWspolne] "
M.JAJKO_W_DIAMENTACH = 100

-- BindableFunction gotowego kontenera albo nil (Invoke bez OnInvoke czekałby bez końca)
local function sygnal(kontener: string, gotowy: string, nazwa: string): BindableFunction?
	local k = workspace:FindFirstChild(kontener)
	if not k or k:GetAttribute(gotowy) ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function wolaj(f: BindableFunction?, ...: any): any
	if not f then
		return nil
	end
	local args = table.pack(...)
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke(table.unpack(args, 1, args.n))
	end)
	if not ok then
		warn(P .. tostring(w))
		return nil
	end
	return w
end

local function jajka(gracz: Player, ile: number): { any }
	local f = sygnal("PetyProba", "SerwerPetowGotowy", "SterowanieSerwera")
	local w = wolaj(f, "premium_losuj", gracz, Sklep.Jajko.id, ile)
	if type(w) ~= "table" or w.ok ~= true then
		return {}
	end
	local id = {}
	for i, x in ipairs(w.wyniki) do
		id[i] = x.pet
	end
	local d = wolaj(f, "premium_daj", gracz, id)
	local dane = {}
	if type(d) == "table" and d.ok == true then
		for _, x in ipairs(d.dane) do
			for _, n in ipairs(w.wyniki) do
				if n.pet == x.pet then
					table.insert(dane, { pet = x.pet, nazwa = n.nazwa, rzadkosc = n.rzadkosc, nowy = x.nowy == true })
					break
				end
			end
		end
	end
	return dane
end

function M.daj(gracz: Player, n: any, zrodlo: string): any
	local waluta = sygnal("StanGracza", "SerwerStanuGotowy", "SterowanieSerwera")
	if not waluta then
		return { ok = false, powod = "wczytywanie" }
	end
	local w: any = { ok = true, rybki = n.rybki or 0, diamenty = n.diamenty or 0, pety = {} }
	if n.przedmiot then
		local p = wolaj(sygnal("Kuznia", "SerwerKuzniGotowy", "Sklep"), "losowy", gracz, n.przedmiot)
		if type(p) ~= "table" or p.ok ~= true then
			return { ok = false, powod = if type(p) == "table" and p.powod == "pelno" then "pelno" else "blad" }
		end
		w.przedmiot = p.przedmiot
	end
	if (n.jajka or 0) > 0 then
		w.pety = jajka(gracz, n.jajka)
		w.diamenty += (n.jajka - #w.pety) * M.JAJKO_W_DIAMENTACH
	end
	if w.rybki > 0 or w.diamenty > 0 then
		local d = wolaj(waluta, "nagroda", gracz,
			{ zloto = w.rybki, gemy = w.diamenty, doswiadczenie = 0, tokeny_krainy = 0, kraina = "" }, zrodlo)
		if type(d) ~= "table" or d.ok ~= true then
			warn(P .. "waluta odrzucona: " .. tostring(d and d.powod))
			if not w.przedmiot and #w.pety == 0 then
				return { ok = false, powod = "blad" }
			end
			w.rybki, w.diamenty = 0, 0
		end
	end
	return w
end

return M
