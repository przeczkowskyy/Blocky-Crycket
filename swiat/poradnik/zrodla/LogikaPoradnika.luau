--[[
	LogikaPoradnika — czysta logika poradnika v3 (film i prowadzenie za rękę, Karol 2.01.2027; ModuleScript, swiat/poradnik).
	Lustro w Pythonie: swiat/poradnik/logika_poradnika.py; przypadki wzorcowe w DanePoradnika.przypadki — serwer przy
	starcie sprawdza zgodność (atrybut kontenera ZgodnoscLogiki), test offline robi to samo w luau_mini.

		czyUruchomic(D, info) → { ok, powod }    info: studio, user_id, dla, proba_do, teraz, w_probie, od_nowa, koniec,
		                                          pominiety, nowy, poziom, wygrane (D-280, 15.12.2026: każdy nowy gracz)
		zProfilu(D, wpis) → { krok, koniec, pominiety, dary, sek, samo }
		doProfilu(D, st) → { v, krok, koniec, pominiety, dary, sek, samo }
		pomin(D, st) → stan „pominiety” (SKIP z wersji 1365; od D-282 bez przycisku — tylko haczyk prób)
		limitKroku(D, krok) → sekundy (0 = bez limitu)   czySamo(D, krok, sek) → bool   (ciche zabezpieczenie, D-282)
		nastepny(D, krok, zdarzenie) → krok       numer(D, krok) → 1…D.widoczne albo 0
		wydatek(D, krok) → { zrodlo, cel } | nil  ileDolozyc(D, ma) → liczba składników do dołożenia
		czyje(napis, nazwa) → bool                wygranaSlime(D, info) → bool
		koniecZAtrybutu(war, napis, nazwa) → "koniec" | "ponow" | nil
		podpisPakietu(wpis, pola) → napis         koniecZmiany(war, przed, stara, nowa) → bool
		wezlyKupione(war, poziomy, klasowa) → bool (D-297: krok drzewka — SKILL SLOT I i pierwsza umiejętność klasy)
		trasaBiegu(B, os, skad, dokad) → { {x, z}, … }  (v3: bieg za królem osią Bramy Leśnej)
	Bez Roblox API (sprawdza się w luau_mini).
]]
local L = {}

local function liczba(v): boolean
	return type(v) == "number" and v == v and v > -math.huge and v < math.huge
end

function L.czyUruchomic(D, info)
	if type(info) ~= "table" then
		return { false, "zle_dane" }
	end
	if liczba(info.proba_do) and liczba(info.teraz) and info.teraz < info.proba_do and info.w_probie ~= true then
		return { false, "proba_gry" }
	end
	-- „od nowa” tylko w Studio i tylko dla konta z atrybutu kontenera (Karol: każde Play od zera)
	local dla = info.dla
	if info.od_nowa == true and info.studio == true and liczba(dla) and dla > 0 and info.user_id == dla then
		return { true, "od_nowa" }
	end
	if info.koniec == true then
		return { false, "ukonczony" }
	end
	if info.pominiety == true then
		return { false, "pominiety" }
	end
	-- D-280: gracz bez wpisu poradnika, który ma już postęp (poziom albo wygrane), poradnika nie dostaje
	local W = D.weteran
	if info.nowy == true then
		if (liczba(info.poziom) and info.poziom > W.poziom_maks) or (liczba(info.wygrane) and info.wygrane > W.wygrane_maks) then
			return { false, "weteran" }
		end
	end
	return { true, "ok" }
end

-- słownik flag z profilu: tylko klucze-napisy z wartością true
local function flagi(t)
	local w = {}
	if type(t) == "table" then
		for k, v in t do
			if type(k) == "string" and v == true then
				w[k] = true
			end
		end
	end
	return w
end

-- sek: sekundy czasu w grze w bieżącym kroku (D-282); samo: kroki zakończone przez ciche zabezpieczenie
function L.zProfilu(D, wpis)
	local kroki = D.kroki
	local st = { krok = kroki[1], koniec = false, pominiety = false, dary = {}, sek = 0, samo = {} }
	if type(wpis) ~= "table" then
		return st
	end
	st.dary = flagi(wpis.dary)
	st.samo = flagi(wpis.samo)
	if liczba(wpis.sek) and wpis.sek >= 0 then
		st.sek = math.floor(wpis.sek)
	end
	if wpis.koniec == true or wpis.pominiety == true then
		st.krok = kroki[#kroki]
		st.koniec = true
		st.sek = 0
		st.pominiety = wpis.pominiety == true
		return st
	end
	local k = wpis.krok
	if type(k) == "string" then
		for _, x in kroki do
			if x == k then
				st.krok = k
				return st
			end
		end
		-- krok z poradnika v2, którego już nie ma → odpowiednik, czas kroku od zera
		if type(D.dawne[k]) == "string" then
			st.krok = D.dawne[k]
			st.sek = 0
		end
	end
	return st
end

local function dary(t)
	local w = {}
	if type(t) == "table" then
		for k, v in t do
			if v == true then
				w[k] = true
			end
		end
	end
	return w
end

function L.doProfilu(D, st)
	return { v = D.wersja, krok = st.krok, koniec = st.koniec == true, pominiety = st.pominiety == true, dary = dary(st.dary),
		sek = if liczba(st.sek) and st.sek >= 0 then math.floor(st.sek) else 0, samo = dary(st.samo) }
end

-- stan „pominiety” (SKIP TUTORIAL był tylko w wersji 1365 — D-282: poradnik obowiązkowy; profil zostaje takim graczom,
-- a odtwarza go tylko haczyk prób): krok „gotowe”, koniec i pominiety; dary i samo zostają; ukończony bez zmian
function L.pomin(D, st)
	if type(st) ~= "table" or st.koniec == true then
		return st
	end
	return { krok = D.kroki[#D.kroki], koniec = true, pominiety = true, dary = dary(st.dary), sek = 0, samo = dary(st.samo) }
end

-- ciche zabezpieczenie (D-282): po ilu sekundach czasu w grze krok kończy się sam; kroki spoza łańcucha → 0 (bez limitu)
function L.limitKroku(D, krok): number
	if type(krok) ~= "string" or D.przejscia[krok] == nil then
		return 0
	end
	local v = D.samo.limity[krok]
	return if liczba(v) and v > 0 then v else D.samo.limit_s
end

function L.czySamo(D, krok, sek): boolean
	local lim = L.limitKroku(D, krok)
	return lim > 0 and liczba(sek) and sek >= lim
end

function L.nastepny(D, krok, zdarzenie)
	if type(krok) ~= "string" then
		return krok
	end
	local p = D.przejscia[krok]
	if type(p) ~= "table" or type(zdarzenie) ~= "string" then
		return krok
	end
	local n = p[zdarzenie]
	if type(n) == "string" then
		return n
	end
	return krok
end

-- numer na pasku (STEP n/5): kilka kroków może mieć ten sam (D.numery); kroki bez numeru → 0
function L.numer(D, krok): number
	local n = if type(krok) == "string" then D.numery[krok] else nil
	return if liczba(n) then n else 0
end

-- jedyny dozwolony wydatek kroku (D-292, 16.12.2026: pełna cena — blokada stanu gracza, bez bonu)
function L.wydatek(D, krok)
	local e = if type(krok) == "string" then D.etapy[krok] else nil
	local b = if type(e) == "table" then e.wydatek else nil
	if type(b) ~= "table" then
		return nil
	end
	return { zrodlo = b.zrodlo, cel = b.cel }
end

-- warunek końca „atrybut_kontenera”: atrybut „<gracz>:…” po akcji → "koniec", "ponow" (akcja bez sukcesu — do powtórzenia)
-- albo nil (nie ten gracz)
function L.koniecZAtrybutu(war, napis, nazwa)
	if type(war) ~= "table" or not L.czyje(napis, nazwa) then
		return nil
	end
	if type(war.ponow) == "string" and string.find(napis, war.ponow, 1, true) then
		return "ponow"
	end
	if type(war.sukces) == "string" and not string.find(napis, war.sukces, 1, true) then
		return nil
	end
	return "koniec"
end

function L.ileDolozyc(D, ma): number
	local cel = D.kuznia.ile_skladnika
	if not liczba(ma) or ma < 0 then
		ma = 0
	end
	return math.max(0, cel - math.floor(ma))
end

function L.czyje(napis, nazwa): boolean
	if type(napis) ~= "string" or type(nazwa) ~= "string" or nazwa == "" then
		return false
	end
	local n = nazwa .. ":"
	return string.sub(napis, 1, #n) == n
end

function L.wygranaSlime(D, info): boolean
	return type(info) == "table" and info.gatunek == D.walka.gatunek and info.wynik == D.walka.wygrana
end

-- warunek „pakiet” (questy): podpis pól pakietu profilu — lista → jej napisy, słownik → klucze z true; posortowane
function L.podpisPakietu(wpis, pola): string
	if type(pola) ~= "table" then
		return ""
	end
	if type(wpis) ~= "table" then
		wpis = {} -- brak pakietu = pusty pakiet
	end
	local czesci = {}
	for _, pole in pola do
		local v = if type(pole) == "string" then wpis[pole] else nil
		local el = {}
		if type(v) == "table" then
			for k, x in v do
				if type(k) == "number" and type(x) == "string" then
					table.insert(el, x)
				elseif type(k) == "string" and x == true then
					table.insert(el, k)
				end
			end
		end
		-- sortowanie przez wstawianie (luau_mini testów offline nie ma table.sort; listy są krótkie)
		for i = 2, #el do
			local x = el[i]
			local j = i - 1
			while j >= 1 and el[j] > x do
				el[j + 1] = el[j]
				j = j - 1
			end
			el[j + 1] = x
		end
		table.insert(czesci, tostring(pole) .. "=" .. table.concat(el, ","))
	end
	return table.concat(czesci, ";")
end

-- warunek „atrybut_gracza_zmiana”: wartość inna niż przy wejściu; z „bez_nil” tylko zmiana jednej wartości na inną
function L.koniecZmiany(war, przed, stara, nowa): boolean
	if type(war) == "table" and war.bez_nil == true then
		return stara ~= nil and nowa ~= nil and nowa ~= stara
	end
	return nowa ~= przed
end

-- warunek „atrybut_gracza_wezly” (D-297, Karol 17.12): każdy węzeł z war.wezly ma poziom >= 1 w poziomy ({id = poziom}
-- z atrybutu SkillTree); „klasa” = pierwsza umiejętność klasy gracza (klasowa) — bez klasy (nil) ten wpis się pomija
function L.wezlyKupione(war, poziomy, klasowa): boolean
	if type(war) ~= "table" or type(war.wezly) ~= "table" or type(poziomy) ~= "table" then
		return false
	end
	for _, w in war.wezly do
		if w == "klasa" and klasowa == nil then
			continue
		end
		local id = if w == "klasa" then klasowa else w
		local n = if type(id) == "string" then poziomy[id] else nil
		if not (liczba(n) and n >= 1) then
			return false
		end
	end
	return true
end

-- trasa biegu za królem (v3) w rzucie z góry: punkty { x, z } po punkcie startu. os = { x, z } markera Bramy Leśnej (albo
-- nie-tabela = prosto). B.osie: odcinki { od, do } studów od markera, na których biegnie się osią bramy (między filarami
-- i przez bramę z pni, potem przez furtkę płotu na polanie); na oś schodzi się i z niej zbacza po skosie, dalej prosto
function L.trasaBiegu(B, os, skad, dokad)
	if type(os) ~= "table" then
		return { dokad }
	end
	local s = if dokad[1] >= skad[1] then 1 else -1
	local n = #B.osie
	local P = {}
	for i = 1, n do
		local o = B.osie[if s > 0 then i else n + 1 - i]
		local pocz = os[1] + (if s > 0 then o[1] else o[2])
		local kon = os[1] + (if s > 0 then o[2] else o[1])
		if (skad[1] - kon) * s < 0 and (dokad[1] - pocz) * s > 0 then
			if (skad[1] - pocz) * s < 0 then
				table.insert(P, { pocz, os[2] })
			else -- start w środku odcinka: po skosie na oś
				local wej = skad[1] + s * math.abs(skad[2] - os[2])
				if (wej - kon) * s < 0 and (wej - dokad[1]) * s < 0 then
					table.insert(P, { wej, os[2] })
				end
			end
			if (dokad[1] - kon) * s > 0 then
				table.insert(P, { kon, os[2] })
			else -- cel w środku odcinka: po skosie z osi
				local wyj = dokad[1] - s * math.abs(dokad[2] - os[2])
				local od = if #P > 0 then P[#P][1] else skad[1]
				if (wyj - od) * s > 0 then
					table.insert(P, { wyj, os[2] })
				end
			end
		end
	end
	table.insert(P, dokad)
	return P
end

------------------------------------------------------------------ zgodność z lustrem
local function rowne(a, b): boolean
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
	for k, v in b do
		if a[k] == nil and v ~= nil then
			return false
		end
	end
	return true
end
L.rowne = rowne

function L.wywolaj(D, f, a)
	if f == "czyUruchomic" then
		return L.czyUruchomic(D, a[1])
	elseif f == "zProfilu" then
		return L.zProfilu(D, a[1])
	elseif f == "doProfilu" then
		return L.doProfilu(D, a[1])
	elseif f == "pomin" then
		return L.pomin(D, a[1])
	elseif f == "limitKroku" then
		return L.limitKroku(D, a[1])
	elseif f == "czySamo" then
		return L.czySamo(D, a[1], a[2])
	elseif f == "nastepny" then
		return L.nastepny(D, a[1], a[2])
	elseif f == "numer" then
		return L.numer(D, a[1])
	elseif f == "wydatek" then
		return L.wydatek(D, a[1])
	elseif f == "ileDolozyc" then
		return L.ileDolozyc(D, a[1])
	elseif f == "czyje" then
		return L.czyje(a[1], a[2])
	elseif f == "wygranaSlime" then
		return L.wygranaSlime(D, a[1])
	elseif f == "koniecZAtrybutu" then
		return L.koniecZAtrybutu(a[1], a[2], a[3])
	elseif f == "podpisPakietu" then
		return L.podpisPakietu(a[1], a[2])
	elseif f == "koniecZmiany" then
		return L.koniecZmiany(a[1], a[2], a[3], a[4])
	elseif f == "wezlyKupione" then
		return L.wezlyKupione(a[1], a[2], a[3])
	elseif f == "trasaBiegu" then
		return L.trasaBiegu(a[1], a[2], a[3], a[4])
	end
	return "nieznana funkcja"
end

function L.sprawdzPrzypadki(D)
	local bledy = {}
	local n = 0
	for i, p in D.przypadki do
		n += 1
		local w = L.wywolaj(D, p.f, p.a)
		if w == nil then
			w = false
		end
		if not rowne(w, p.w) then
			table.insert(bledy, p.f .. " #" .. tostring(i))
		end
	end
	return #bledy == 0, n, bledy
end

return L
