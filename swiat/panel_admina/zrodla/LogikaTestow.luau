--[[
	LogikaTestow — czysta logika narzędzi testowych panelu admina (ModuleScript Workspace/PanelAdmina/Moduly/LogikaTestow;
	pakiet swiat/panel_admina, Paweł 24.12.2026: „admin panel służący do testowania gry pozwalający na odpalanie z silnika
	poszczególnych rzeczy, jak np. walki z przeciwnikami, animacje, dane, podgląd okien”). Bez game, workspace, Instance
	i czasu — tę samą logikę sprawdza test bez Studio (testy/test_panelu.py, luau_mini).

	Dane = Moduly/Walka/Dane silnika walki krainy (kontener LasPasGra, BagnoPasGra…) — źródło przeciwników i umiejętności.

	T.przeciwnicy(Dane) → { { id, nazwa, kraina, ranga } } w kolejności danych
	T.umiejetnosci(Dane, klasa) → { { id, nazwa, rodzaj } } — rodzaj: "aktywna" | "super" | "pasywna"; kolejność: rodzaj, id
	T.konfiguracja(Dane, wsad) → cfg | nil, powod — wsad od klienta: { bohater = "moj" | "wzor", klasa, poziom,
	    umiejetnosci = { id }, pelnaMana, przeciwnik, poziomPrzeciwnika, ziarno (0 = losowe) }; cfg ma tylko te pola
	T.postac(cfg, moj, wzor) → opis postaci silnika — moj = opis bohatera gracza (StanGracza), wzor = postać wzorcowa;
	    puste umiejetnosci = sloty zostają; oryginał nietknięty
	T.zmiana(pole, wartosc, rasy) → atrybut, wartość | nil, powod — zamknięta lista danych gracza do zmiany
]]

local T = {}

T.KLASY = { "wojownik", "zwiadowca", "mag" }
T.KLASA_GRY = { wojownik = "Warrior", zwiadowca = "Scout", mag = "Mage" }
T.STRAZNICY = { las = "PokonalStraznikaLasu", bagno = "PokonalStraznikaBagna", dzungla = "PokonalStraznikaDzungli",
	pustynia = "PokonalStraznikaPustyni", gory = "PokonalStraznikaGor" }
T.KRAINY = { "las", "bagno", "dzungla", "pustynia", "gory" }
T.LICZBY = {
	poziom = { atrybut = "Level", min = 1, maks = 999 },
	xp = { atrybut = "XP", min = 0, maks = 1000000000 },
	rybki = { atrybut = "Gold", min = 0, maks = 999999999 },
	diamenty = { atrybut = "Gems", min = 0, maks = 999999999 },
}
T.ZIARNO_MAKS = 2147483646

function T.calkowita(v, min: number, maks: number): boolean
	return type(v) == "number" and v == v and v >= min and v <= maks and math.floor(v) == v
end

local function jest(lista, v): boolean
	for _, x in lista do
		if x == v then
			return true
		end
	end
	return false
end

function T.przeciwnicy(Dane)
	local w = {}
	for _, d in Dane.przeciwnicy do
		table.insert(w, { id = d.id, nazwa = d.nazwa, kraina = d.kraina or "", ranga = d.ranga or "" })
	end
	return w
end

function T.umiejetnosci(Dane, klasa: string)
	local w = {}
	for id, u in Dane.umiejetnosci do
		if u.klasa == klasa then
			table.insert(w, { id = id, nazwa = u.nazwa, rodzaj = if u.super ~= nil then "super" else "aktywna" })
		end
	end
	for id, u in Dane.pasywne do
		if u.klasa == klasa or u.klasa == "" then
			table.insert(w, { id = id, nazwa = u.nazwa, rodzaj = "pasywna" })
		end
	end
	local kolej = { aktywna = 1, super = 2, pasywna = 3 }
	table.sort(w, function(a, b)
		if a.rodzaj ~= b.rodzaj then
			return kolej[a.rodzaj] < kolej[b.rodzaj]
		end
		return a.id < b.id
	end)
	return w
end

function T.konfiguracja(Dane, wsad)
	if type(wsad) ~= "table" then
		return nil, "zle_dane"
	end
	if wsad.bohater ~= "moj" and wsad.bohater ~= "wzor" then
		return nil, "zly_bohater"
	end
	if not jest(T.KLASY, wsad.klasa) then
		return nil, "zla_klasa"
	end
	local maks = Dane.stale.poziom_maks
	if not T.calkowita(wsad.poziom, 1, maks) or not T.calkowita(wsad.poziomPrzeciwnika, 1, maks) then
		return nil, "zly_poziom"
	end
	local znany = false
	for _, d in Dane.przeciwnicy do
		if d.id == wsad.przeciwnik then
			znany = true
		end
	end
	if not znany then
		return nil, "zly_przeciwnik"
	end
	local ziarno = wsad.ziarno
	if ziarno == nil then
		ziarno = 0
	end
	if not T.calkowita(ziarno, 0, T.ZIARNO_MAKS) then
		return nil, "zle_ziarno"
	end
	local um = {}
	if wsad.umiejetnosci ~= nil then
		if type(wsad.umiejetnosci) ~= "table" or #wsad.umiejetnosci > Dane.stale.maks_slotow then
			return nil, "zle_umiejetnosci"
		end
		for i = 1, #wsad.umiejetnosci do
			local id = wsad.umiejetnosci[i]
			local u = nil
			if type(id) == "string" then
				u = Dane.umiejetnosci[id] or Dane.pasywne[id]
			end
			if u == nil or (u.klasa ~= "" and u.klasa ~= wsad.klasa) or jest(um, id) then
				return nil, "zle_umiejetnosci"
			end
			table.insert(um, id)
		end
	end
	return { bohater = wsad.bohater, klasa = wsad.klasa, poziom = wsad.poziom, umiejetnosci = um,
		pelnaMana = wsad.pelnaMana == true, przeciwnik = wsad.przeciwnik, poziomPrzeciwnika = wsad.poziomPrzeciwnika,
		ziarno = ziarno }
end

local function kopia(t)
	local w = {}
	for k, v in t do
		w[k] = v
	end
	return w
end

function T.postac(cfg, moj, wzor)
	local p = kopia(if cfg.bohater == "moj" then moj else wzor)
	if #cfg.umiejetnosci > 0 then
		p.umiejetnosci = cfg.umiejetnosci
		-- poziomy umiejętności z drzewka: silnik przyjmuje je tylko dla umiejętności w slotach
		if p.poziomy_umiejetnosci ~= nil then
			local pu = {}
			for id, n in p.poziomy_umiejetnosci do
				if jest(cfg.umiejetnosci, id) then
					pu[id] = n
				end
			end
			p.poziomy_umiejetnosci = pu
		end
	end
	if cfg.pelnaMana then
		local premie = kopia(p.premie or {})
		premie.mana_startowa = 100
		p.premie = premie
	end
	return p
end

function T.zmiana(pole, wartosc, rasy)
	if type(pole) ~= "string" then
		return nil, "zle_pole"
	end
	local l = T.LICZBY[pole]
	if l ~= nil then
		if not T.calkowita(wartosc, l.min, l.maks) then
			return nil, "zla_wartosc"
		end
		return l.atrybut, wartosc
	end
	if pole == "klasa" then
		local k = if type(wartosc) == "string" then T.KLASA_GRY[wartosc] else nil
		if k == nil then
			return nil, "zla_wartosc"
		end
		return "Class", k
	end
	if pole == "rasa" then
		if type(wartosc) ~= "string" or not jest(rasy, wartosc) then
			return nil, "zla_wartosc"
		end
		return "Race", wartosc
	end
	if type(wartosc) == "boolean" then
		for _, k in T.KRAINY do
			if pole == "straznik_" .. k then
				return T.STRAZNICY[k], wartosc
			end
		end
	end
	return nil, "zle_pole"
end

return T
