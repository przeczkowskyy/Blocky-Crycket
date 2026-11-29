--[[
	LogikaBramy — czysta logika stanu Bramy Leśnej gracza (ModuleScript; lustro: swiat/brama_klodka/logika_bramy.py).
	Stan gracza: { klucz = bool, otwarta = bool }. W profilu leży jako pakiet D.pakiet (Sygnaly/DanePakietu): profil bez
	wpisu — każdy stary profil — to brama zamknięta i klucz jeszcze nie dany. Bez Roblox API: sprawdza się w luau_mini.
]]
local L = {}

function L.nowyStan()
	return { klucz = false, otwarta = false }
end

-- wpis profilu → stan; brak wpisu i śmieci = zamknięta, bez klucza; otwarta zawsze znaczy, że klucz był
function L.zProfilu(wpis)
	if type(wpis) ~= "table" then
		return L.nowyStan()
	end
	if wpis.otwarta == true then
		return { klucz = true, otwarta = true }
	end
	return { klucz = wpis.klucz == true, otwarta = false }
end

function L.doProfilu(D, st)
	return { v = D.wersja, klucz = st.klucz == true, otwarta = st.otwarta == true }
end

-- czy dać klucz teraz; ctx: wczytany, w_miasteczku, ma_rase, s_w_miasteczku, s_od_wejscia → { dac, powod }
function L.kluczPoWejsciu(D, st, ctx)
	local K = D.klucz
	if st.otwarta or st.klucz then
		return { dac = false, powod = "juz_ma" }
	end
	if not ctx.wczytany then
		return { dac = false, powod = "profil" }
	end
	if not ctx.w_miasteczku then
		return { dac = false, powod = "poza_miasteczkiem" }
	end
	if ctx.s_w_miasteczku < K.opoznienie_s then
		return { dac = false, powod = "czeka" }
	end
	if ctx.ma_rase then
		return { dac = true, powod = "wybrana_rasa" }
	end
	if ctx.s_od_wejscia >= K.awaryjnie_s then
		return { dac = true, powod = "po_czasie" }
	end
	return { dac = false, powod = "czeka_na_rase" }
end

-- czy wolno zacząć otwieranie; ctx: odleglosc (nil = brak postaci), s_od_ostatniej (nil = pierwsza próba) → { ok, powod }
function L.otworz(D, st, ctx)
	local O = D.otwarcie
	if st.otwarta then
		return { ok = false, powod = "juz_otwarta" }
	end
	if not st.klucz then
		return { ok = false, powod = "brak_klucza" }
	end
	if ctx.odleglosc == nil or ctx.odleglosc > O.zasieg then
		return { ok = false, powod = "za_daleko" }
	end
	if ctx.s_od_ostatniej ~= nil and ctx.s_od_ostatniej < O.odstep_s then
		return { ok = false, powod = "zbyt_szybko" }
	end
	return { ok = true, powod = "ok" }
end

function L.poKluczu(st)
	return { klucz = true, otwarta = st.otwarta == true }
end

function L.poOtwarciu(st)
	return { klucz = true, otwarta = true }
end

local function rowne(a, b)
	if type(a) ~= type(b) then
		return false
	end
	if type(a) ~= "table" then
		return a == b
	end
	for k, v in a do
		if not rowne(v, b[k]) then
			return false
		end
	end
	for k, _ in b do
		if a[k] == nil then
			return false
		end
	end
	return true
end

-- przypadki wzorcowe z lustra w Pythonie (D.przypadki) → ok, ile, lista niezgodności
function L.sprawdzPrzypadki(D)
	local bledy = {}
	local n = 0
	for _, p in D.przypadki do
		n += 1
		local wynik
		if p.f == "zProfilu" then
			wynik = L.zProfilu(p.wpis)
		elseif p.f == "doProfilu" then
			wynik = L.doProfilu(D, p.stan)
		elseif p.f == "kluczPoWejsciu" then
			wynik = L.kluczPoWejsciu(D, p.stan, p.ctx)
		elseif p.f == "otworz" then
			wynik = L.otworz(D, p.stan, p.ctx)
		elseif p.f == "poKluczu" then
			wynik = L.poKluczu(p.stan)
		elseif p.f == "poOtwarciu" then
			wynik = L.poOtwarciu(p.stan)
		end
		if not rowne(wynik, p.wynik) then
			table.insert(bledy, p.nazwa)
		end
	end
	return #bledy == 0, n, bledy
end

return L
