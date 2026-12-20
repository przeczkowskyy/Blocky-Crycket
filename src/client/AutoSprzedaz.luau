--!strict
--[[
	AutoSprzedaz — auto-sprzedaż świeżo wykutych przedmiotów według ustawień z okna opcji (D-312, Paweł 20.12.2026).

	Ustawienia (włączona, próg) trzyma okno opcji (OknoOpcjiClient woła AutoSprzedaz.ustaw po wczytaniu i po każdej
	zmianie). Okno kuźni po zamknięciu karty wyniku woła AutoSprzedaz.wykuty(przedmiot, nowy): gdy przedmiot spełnia
	warunki, idzie zwykłe żądanie „sprzedaj” do serwera kuźni (ReplicatedStorage.Kuznia) — cenę i wszystkie odmowy
	(założony, ostatnia broń klasy, ocena S+, zaklęcie) rozstrzyga serwer.

	Auto-sprzedaż NIGDY nie rusza: przedmiotu założonego, Unique, pierwszej sztuki danego przedmiotu (nowy = true —
	nie ma go jeszcze w Indexie), przedmiotu z oceną statystyki S, SS albo SSS, przedmiotu z zaklęciem ani rzadkości
	równej lub wyższej od progu („Sell everything below”).

	local sprzedano, rybki = AutoSprzedaz.wykuty(w.przedmiot, w.nowy)
]]
local RS = game:GetService("ReplicatedStorage")

local D = require(RS:WaitForChild("Shared"):WaitForChild("OpcjeDane")) :: any

local M = {}

local wlaczona, prog = false, D.Domyslne.prog :: string

function M.ustaw(auto: boolean, nowyProg: string)
	wlaczona = auto == true
	if D.CzyProg[nowyProg] then
		prog = nowyProg
	end
end

function M.stan(): (boolean, string)
	return wlaczona, prog
end

-- czy ten przedmiot poszedłby na auto-sprzedaż (sama decyzja, bez żądania) → (tak, potwierdzam)
function M.czySprzedac(p: any, nowy: any): (boolean, boolean)
	if not wlaczona or type(p) ~= "table" or type(p.uid) ~= "string" then
		return false, false
	end
	-- okno kuźni (KuzniaSerwer) podaje rzadkość z wielkiej litery („Common”), serwer małymi — porównujemy małymi
	local rz = if type(p.rzadkosc) == "string" then string.lower(p.rzadkosc) else ""
	local ranga = D.Ranga[rz]
	if not ranga or rz == "unique" or ranga >= D.Ranga[prog] then
		return false, false
	end
	if nowy == true or p.zalozony == true or p.zaklecie ~= nil then
		return false, false
	end
	if type(p.oceny) == "table" then
		for _, o in pairs(p.oceny) do
			if D.OcenyChronione[o] then
				return false, false
			end
		end
	end
	-- Epic i wyżej serwer sprzedaje tylko z potwierdzeniem; niżej go nie dajemy, więc ocenę S+ i zaklęcie
	-- zatrzyma także serwer (odmowa „potwierdz”)
	return true, ranga >= D.Ranga.epic
end

-- po karcie wyniku kuźni: sprzedaje, jeśli trzeba → (sprzedano, rybki za sztukę)
function M.wykuty(p: any, nowy: any): (boolean, number)
	local tak, potwierdzam = M.czySprzedac(p, nowy)
	if not tak then
		return false, 0
	end
	local rf = RS:FindFirstChild("Kuznia")
	if not (rf and rf:IsA("RemoteFunction")) then
		return false, 0
	end
	local w: any = nil
	for _ = 1, 3 do -- serwer kuźni przyjmuje jedno żądanie na ok. 0,25 s
		local ok, odp = pcall(function()
			return (rf :: RemoteFunction):InvokeServer("sprzedaj", { p.uid }, potwierdzam)
		end)
		w = if ok then odp else nil
		local powod = if type(w) == "table" then (w.powod or (type(w.odmowy) == "table" and w.odmowy[p.uid])) else nil
		if powod == "za_szybko" or powod == "zajety" then
			task.wait(0.35)
		else
			break
		end
	end
	if type(w) ~= "table" or w.ok ~= true or type(w.sprzedane) ~= "table" or w.sprzedane[1] ~= p.uid then
		return false, 0
	end
	return true, if type(w.zloto) == "number" then w.zloto else (if type(p.cena) == "number" then p.cena else 0)
end

return M
