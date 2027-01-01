--!strict
--[[
	NagrodyWspolne — wypłata nagrody złożonej z kilku rzeczy (Paweł 1.01.2027: przedmiot i pet w nagrodach dziennych,
	nagrody tygodniowe rankingu pojedynków). Wołają: NagrodyDzienne i Pojedynki. Tylko serwer.

	daj(gracz, { rybki, diamenty, pety, przedmiot }, zrodlo) → { ok = true, rybki, diamenty, pety = { { pet, nazwa, nowy } },
	przedmiot = { id, nazwa, rzadkosc, ikona }? } albo { ok = false, powod } — wtedy gracz nie dostał nic.
	- przedmiot = najniższa rzadkość: serwer kuźni (Sygnaly/Sklep „losowy”) losuje rzecz klasy gracza na jego poziom.
	  Pełny plecak → powod = "pelno".
	- pety = ile losowych legendarnych petów z jajek krain (bez petów ze sklepu; pole `pet` = ten jeden pet zamiast losowania): losuje i daje serwer petów. Pet, którego
	  nie dało się dać (limit kopii), zamienia się w Diamenty (PET_W_DIAMENTACH).
	- Rybki i Diamenty: SterowanieSerwera("nagroda") stanu gracza, źródło z D.nagrody.zrodla.
]]
local M = {}
local P = "[NagrodyWspolne] "
M.PET_W_DIAMENTACH = 100
M.RZADKOSC_PETA = "legendarny"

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

local function losowePety(gracz: Player, ile: number, tylko: string?): { any }
	local w = wolaj(sygnal("PetyProba", "SerwerPetowGotowy", "SterowanieSerwera"), "nagroda_pety", gracz, M.RZADKOSC_PETA, ile, tylko)
	return if type(w) == "table" and w.ok == true then w.dane else {}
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
	if (n.pety or 0) > 0 then
		w.pety = losowePety(gracz, n.pety, n.pet)
		w.diamenty += (n.pety - #w.pety) * M.PET_W_DIAMENTACH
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
