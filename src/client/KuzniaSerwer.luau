--[[
	KuzniaSerwer — dostawca danych kuźni i enchantera z PRAWDZIWEGO serwera (swiat/kuznia, D-214), w tym samym kształcie
	co KuzniaAtrapa, żeby okna działały bez przebudowy (Paweł 2.12.2026: „staty broni mają się dodawać do moich
	statystyk”). Serwer rozstrzyga wszystko: zapis egzemplarzy w profilu gracza, koszt w Rybkach, token krainy,
	łup składników z potworów, a założony egzemplarz idzie do walki przez Modyfikatory (statystyki i zaklęcie).

	Styk: ReplicatedStorage/Kuznia i ReplicatedStorage/Enchanter (RemoteFunction) — opis w swiat/kuznia/README.md.
	Różnice wobec atrapy, które ten moduł tłumaczy:
	- rzadkości serwera są małymi literami („epic”) → id okien („Epic”);
	- statystyki egzemplarza to słownik { Strength = 12 } → lista { { id, nazwa, wartosc } } dla karty wyniku;
	- okno wybiera RODZAJ (Weapon = broń albo druga ręka), serwer chce SLOTU → losujemy slot rodzaju, a gdy pula pusta,
	  próbujemy następnego; krainę wybiera serwer sam (D-283, Karol 15.12: kraina najlepszego składnika wsadu);
	- zaklęcia: serwer losuje jedno z zaklęć, które zna silnik walki (dziś Jad i Ogień), i jego rzadkość; okno ma
	  własną listę z tierami (pytanie 148) — pokazujemy zaklęcie z listy okna, z rzadkością serwera i PRAWDZIWĄ
	  szansą z walki w opisie; tier wynika z rzadkości (common I, rare II, epic/legendary III).
	Sprzedaży serwer jeszcze nie ma (D-197) — cenaSprzedazy zwraca nil, okna pokazują „SOON”.

	K.dostepny(czekaj?) -> boolean
	K.stan() / K.wykuj(rodzaj, wsad) / K.zaloz(uid) / K.zdejmij(uid)       — kuźnia
	K.kosztWykucia(wsad) -> koszt?, kraina?                                — cena wykucia w Rybkach (z odpowiedzi „stan”)
	K.podglad(rodzaj, wsad) -> { ok, szanse, podglad?, podglady, kraina, koszt } — D-283: stałe szanse i przedmiot wskazany
	                                                                          wsadem (podglady: każdy możliwy, z szansaSlotu)
	K.ulepszenie(uid) / K.ulepsz(uid, statystyka, ocena)                  — oceny statystyk na kole (D-245)
	K.enchanter.stan() / .zaklnij(indeks) / .cenaSprzedazy(p) / .sprzedaj(i) — enchanter
	K.synchronizujEkwipunek(Stan) — wczytuje egzemplarze z serwera do EQ i pilnuje zakładania/zdejmowania
]]
local RS = game:GetService("ReplicatedStorage")

local Shared = RS:WaitForChild("Shared")
local Dane = require(Shared:WaitForChild("KuzniaDane")) :: any
local Katalog = require(Shared:WaitForChild("IndeksPrzedmioty")) :: any
local IkonyPrzedmiotow = require(Shared:WaitForChild("IkonyPrzedmiotow")) :: any

local K: any = {}
-- odpala się, gdy synchronizacja EQ ↔ serwery skończyła wysyłać zmiany (okno EQ od razu pyta wtedy o podgląd bohatera)
local zsynchronizowano = Instance.new("BindableEvent")
K.Zsynchronizowano = zsynchronizowano.Event

------------------------------------------------------------ zdalne funkcje (limit serwera: 1 zapytanie / 0,25 s)
local ostatnie: { [string]: number } = {}
local function zdalna(nazwa: string): RemoteFunction?
	local f = RS:FindFirstChild(nazwa)
	return if f and f:IsA("RemoteFunction") then f else nil
end

function K.dostepny(czekaj: number?): boolean
	if zdalna("Kuznia") then
		return true
	end
	if czekaj and czekaj > 0 then
		local f = RS:WaitForChild("Kuznia", czekaj)
		return f ~= nil and f:IsA("RemoteFunction")
	end
	return false
end

local function wolaj(nazwa: string, ...): any
	local f = zdalna(nazwa)
	if not f then
		return { ok = false, powod = "nieczynna", tekst = "The forge is closed right now." }
	end
	local odstep = os.clock() - (ostatnie[nazwa] or 0)
	if odstep < 0.27 then
		task.wait(0.27 - odstep)
	end
	ostatnie[nazwa] = os.clock()
	local ok, w = pcall(f.InvokeServer, f, ...)
	if not ok or type(w) ~= "table" then
		return { ok = false, powod = "blad", tekst = "The forge did not answer. Try again." }
	end
	if w.ok == false and w.powod == "za_szybko" then -- jedno ponowienie po limicie
		task.wait(0.3)
		ostatnie[nazwa] = os.clock()
		ok, w = pcall(f.InvokeServer, f, ...)
		if not ok or type(w) ~= "table" then
			return { ok = false, powod = "blad", tekst = "The forge did not answer. Try again." }
		end
	end
	return w
end

------------------------------------------------------------ tłumaczenie widoku serwera na kształt okien
local function rzadkosc(r: any): string
	if type(r) ~= "string" or r == "" then
		return "Common"
	end
	local id = string.upper(string.sub(r, 1, 1)) .. string.lower(string.sub(r, 2))
	return if Dane.RzadkoscPoId[id] then id else "Common"
end

-- szanse serwera { common = 63.5, … } (procenty) → { Common = 0.635, … } (ułamki, id okien)
local function szanseOkna(sz: any): { [string]: number }?
	if type(sz) ~= "table" then
		return nil
	end
	local out = {}
	for k, v in pairs(sz) do
		if type(v) == "number" then
			local id = rzadkosc(k)
			out[id] = (out[id] or 0) + v / 100
		end
	end
	return out
end

local TIER = { common = 1, rare = 2, epic = 3, legendary = 3, unique = 3 }

local NAZWY_STATYSTYK: { [string]: string } = {}
for _, s in ipairs(Katalog.statystyki or {}) do
	NAZWY_STATYSTYK[s.id] = s.nazwa
end
local KOLEJNOSC_STATYSTYK = { "bron", "pancerz", "tarcza", "Strength", "Constitution", "Intelligence", "Dexterity", "Luck" }

local function listaStatystyk(st: any): { any }
	local w = {}
	if type(st) ~= "table" then
		return w
	end
	for _, k in ipairs(KOLEJNOSC_STATYSTYK) do
		local v = st[k]
		if type(v) == "number" and v ~= 0 then
			local tekst: any = if k == "tarcza" then tostring(math.floor(v * 100 + 0.5)) .. "%" else v
			table.insert(w, { id = k, nazwa = NAZWY_STATYSTYK[k] or k, wartosc = tekst, liczba = v })
		end
	end
	return w
end

local function rodzajSlotu(slot: string?): string
	for _, r in ipairs(Dane.Rodzaje) do
		if slot and r.sloty[slot] then
			return r.id
		end
	end
	return "Weapon"
end

local zaklecieOknaPoId: { [string]: any } = {}
for _, z in ipairs(Dane.Zaklecia or {}) do
	zaklecieOknaPoId[z.id] = z
end

-- zaklęcie serwera { id, rzadkosc, szansa, szansaWalki, nazwa } → wpis listy okna (ikona, nazwa) z rzadkością serwera
-- i prawdziwą szansą z walki w opisie (wartosci = ta sama liczba dla każdego tieru)
local function zaklecieOkna(z: any): (any?, number?)
	if type(z) ~= "table" or type(z.id) ~= "string" then
		return nil, nil
	end
	local baza = zaklecieOknaPoId[z.id]
	local kopia = if baza then table.clone(baza) else { id = z.id, nazwa = string.upper(tostring(z.nazwa or z.id)), ikona = "",
		wzor = "Works on %s%% of hits" }
	local szansa = if type(z.szansaWalki) == "number" and z.szansaWalki > 0 then z.szansaWalki else (tonumber(z.szansa) or 0)
	local pr = math.floor(szansa * 100 + 0.5)
	kopia.wartosci = { pr, pr, pr }
	kopia.rzadkosc = rzadkosc(z.rzadkosc)
	return kopia, TIER[string.lower(tostring(z.rzadkosc or "common"))] or 1
end

-- egzemplarze trzymamy po uid jako TE SAME tabele (EQ i okna odwołują się do nich), aktualizując pola w miejscu
local egzPoUid: { [string]: any } = {}
local function egzemplarzOkna(e: any): any
	local egz = egzPoUid[e.uid] or {}
	egzPoUid[e.uid] = egz
	egz.uid = e.uid
	egz.id = e.id
	egz.nazwa = e.nazwa
	egz.slot = e.slot
	egz.rodzaj = rodzajSlotu(e.slot)
	egz.kraina = e.kraina
	egz.rzadkosc = rzadkosc(e.rzadkosc)
	egz.statystyki = listaStatystyk(e.statystyki)
	egz.staty = if type(e.statystyki) == "table" then table.clone(e.statystyki) else {}
	egz.ikona = if type(e.ikona) == "string" and e.ikona ~= "" then e.ikona else IkonyPrzedmiotow[e.id]
	egz.zaklecie, egz.tierZaklecia = zaklecieOkna(e.zaklecie)
	egz.zalozony = e.zalozony == true
	egz.poziom = e.poziom
	egz.ulepszen = tonumber(e.ulepszen) or 0
	egz.mnoznik = tonumber(e.mnoznik) or 1
	egz.oceny = if type(e.oceny) == "table" then table.clone(e.oceny) else {}
	-- D-269: broń z kuźni — ocena obrażeń mnoży cały cios, a przedział ciosu ma własny rozrzut
	egz.rozrzut = tonumber(e.rozrzut)
	egz.mnoznikCiosu = tonumber(e.mnoznikCiosu)
	-- D-277: cena sprzedaży w Rybkach (liczy serwer) i czy sprzedaż wymaga potwierdzenia — tylko do podglądu
	egz.cena = tonumber(e.cena)
	egz.potwierdz = e.potwierdz == true
	return egz
end

------------------------------------------------------------ kuźnia
K.ostatniStan = nil :: any

local stanEq: any = nil -- EkwipunekStan, ustawia K.wczytajDoEkwipunku / K.synchronizujEkwipunek
function K.stan(): any
	local w = wolaj("Kuznia", "stan")
	if not w.ok then
		return { ok = false, tekst = w.tekst, katalog = {}, skladniki = {}, przedmioty = {} }
	end
	K.ostatniStan = w
	-- serwer mówi tylko „odkryty”; najlepszą wykutą rzadkość (ramka odkrytego kafla) liczymy z egzemplarzy gracza
	local najlepsza: { [string]: string } = {}
	for _, e in ipairs(w.egzemplarze or {}) do
		local r = rzadkosc(e.rzadkosc)
		local dotad = najlepsza[e.id]
		if not dotad or (Dane.StopienRzadkosci[r] or 0) > (Dane.StopienRzadkosci[dotad] or 0) then
			najlepsza[e.id] = r
		end
	end
	local katalog = {}
	for _, p in ipairs(w.katalog or {}) do
		local odkryty = p.odkryty == true
		table.insert(katalog, { id = p.id, nazwa = p.nazwa, rodzaj = rodzajSlotu(p.slot), slot = p.slot, kraina = p.kraina,
			ikona = if type(p.ikona) == "string" and p.ikona ~= "" then p.ikona else IkonyPrzedmiotow[p.id], odkryty = odkryty,
			rzadkosc = if odkryty then (najlepsza[p.id] or "Common") else nil, poziom = p.poziom,
			stopien = if type(p.stopien) == "string" then p.stopien else nil })
	end
	local ile: { [string]: number } = {}
	local cena: { [string]: number } = {} -- Karol 16.12 (D-292): cena sprzedaży sztuki składnika (serwer kuźni, L.cenaSkladnika)
	for _, s in ipairs(w.skladniki or {}) do
		ile[s.id] = s.ile
		cena[s.id] = tonumber(s.cena)
	end
	local skladniki = {}
	for _, s in ipairs(Dane.Skladniki) do
		table.insert(skladniki, { id = s.id, nazwa = s.nazwa, ikona = s.ikona, ile = ile[s.id] or 0, pozycja = s.pozycja,
			ranga = s.ranga, kraina = s.kraina, cena = cena[s.id] })
	end
	local przedmioty = {}
	for _, e in ipairs(w.egzemplarze or {}) do
		table.insert(przedmioty, egzemplarzOkna(e))
	end
	-- Paweł 5.12.2026: składniki z łupu widać w EQ (zakładka OTHERS) — każdy odczyt stanu kuźni odświeża ich stosy
	if stanEq and stanEq.zeSkladnikow and stanEq.zeSkladnikow(skladniki) then
		stanEq.zmieniono()
	end
	return { ok = true, katalog = katalog, skladniki = skladniki, przedmioty = przedmioty, rybki = w.rybki, tokeny = w.tokeny,
		koszty = w.koszty, zalozone = w.zalozone, szanse = szanseOkna(w.szanse), poziom = w.poziom,
		litosc = w.litosc } -- pasek do Legendary (Paweł 23.12.2026)
end

-- Cena wykucia w Rybkach dla wsadu (Paweł 14.12.2026, playtest #31: „u kowala nie pokazuje rybek […] ile trzeba za
-- wykucie”). Liczby z ostatniej odpowiedzi „stan” serwera: koszty = D.koszty.wykucie (ta sama tabela, z której
-- L.ocena bierze opłatę). D-283, Karol 15.12: kraina wykucia = kraina NAJLEPSZEGO składnika wsadu (dalsza kraina,
-- potem dalsza pozycja — jak L.krainaWykucia na serwerze). Pusty wsad albo brak serwera → nil.
function K.kosztWykucia(wsad: { [string]: number }): (number?, string?)
	local st = K.ostatniStan
	if type(st) ~= "table" or type(st.koszty) ~= "table" then
		return nil, nil
	end
	local S = Dane.najlepszySkladnik(wsad)
	local best = S and S.kraina
	local koszt = best and st.koszty[best]
	if type(koszt) ~= "number" then
		return nil, best
	end
	return koszt, best
end

-- angielskie nazwy przedmiotów z katalogu okna Index (serwer kuźni ma nazwy robocze po polsku) — D-283, Karol 15.12
local nazwyAng: { [string]: string }? = nil
local function nazwaAng(id: any, zapas: any): any
	if not nazwyAng then
		local t = {}
		for _, p in ipairs(Katalog.przedmioty or {}) do
			if type(p.id) == "string" and type(p.nazwa) == "string" then
				t[p.id] = p.nazwa
			end
		end
		nazwyAng = t
	end
	return (if type(id) == "string" then (nazwyAng :: any)[id] else nil) or zapas
end

-- D-283, Karol 15.12: podgląd dla okna — stałe szanse rzadkości (z premią drzewka), procent Unique i przedmiot, który
-- wskazuje wsad przy rzucie Common (`podglad`: nazwa, ikona, poziom, ile przedmiotów na szczeblu, następny i szansa
-- na niego). Rodzaj „Weapon” pyta o slot broni (tarcza Wojownika ma własną drabinę). Odmowa serwera (za mało sztuk,
-- zajęty, limit zapytań) → { ok = false, … } — okno zostawia wtedy ostatnie stałe szanse.
function K.podglad(rodzaj: string, wsad: { [string]: number }): any
	local slot = if rodzaj == "Weapon" then "Weapon" else rodzaj
	local w = wolaj("Kuznia", "szanse", nil, wsad, slot)
	if not w.ok then
		return w
	end
	local function popraw(pg: any): any
		if type(pg) ~= "table" then
			return nil
		end
		pg.ikona = if type(pg.ikona) == "string" and pg.ikona ~= "" then pg.ikona else IkonyPrzedmiotow[pg.id]
		pg.ikonaNastepnego = if pg.nastepny then IkonyPrzedmiotow[pg.nastepny] else nil
		pg.nazwa = nazwaAng(pg.id, pg.nazwa)
		pg.nazwaNastepnego = if pg.nastepny then nazwaAng(pg.nastepny, pg.nazwaNastepnego) else nil
		return pg
	end
	-- Karol 16.12, noc: zakładka WEAPONS — serwer podaje każdy przedmiot, który może wypaść (broń albo druga ręka, slot
	-- losuje K.wykuj niżej), z szansą slotu `szansaSlotu`; okno pokazuje wtedy oba zamiast samego miecza
	local lista = {}
	if type(w.podglady) == "table" then
		for _, pg in ipairs(w.podglady) do
			local v = popraw(pg)
			if v then
				table.insert(lista, v)
			end
		end
	end
	local pg = popraw(w.podglad)
	if #lista == 0 and pg then
		lista = { pg }
	end
	return { ok = true, szanse = szanseOkna(w.szanse), podglad = pg, podglady = lista, kraina = w.kraina,
		koszt = w.koszt, szansaWyzej = w.szansaWyzej, gwarancja = w.gwarancja,
		premiaSkladnikow = w.premiaSkladnikow, premiaLegendary = w.premiaLegendary } -- D-323: punkty Legendary za rzadkie składniki i Strażnika
end

function K.wykuj(rodzaj: string, wsad: { [string]: number }): any
	local r = Dane.RodzajPoId[rodzaj]
	local sloty = {}
	for slot in pairs(r and r.sloty or { [rodzaj] = true }) do
		table.insert(sloty, slot)
	end
	-- losowa kolejność slotów rodzaju (broń / druga ręka); pusta pula — następny slot
	for i = #sloty, 2, -1 do
		local j = math.random(1, i)
		sloty[i], sloty[j] = sloty[j], sloty[i]
	end
	local sz = wolaj("Kuznia", "szanse", nil, wsad)
	if not sz.ok then
		return sz
	end
	local w: any = nil
	for _, slot in ipairs(sloty) do
		w = wolaj("Kuznia", "wykuj", nil, slot, wsad)
		if w.ok or w.powod ~= "pusta_pula" then
			break
		end
	end
	if not w or not w.ok then
		return w or { ok = false, tekst = "Cannot forge" }
	end
	return { ok = true, przedmiot = egzemplarzOkna(w.przedmiot), szanse = szanseOkna(sz.szanse) or {}, nowy = w.nowy == true,
		koszt = w.koszt, rybki = w.rybki }
end

-- ulepszanie ocen na kole (D-245, okno UPGRADE od 9.12.2026): plany każdej statystyki egzemplarza (obecna ocena i cele
-- z szansą, liczbą rolek i kosztem) i samo ulepszenie — przebieg rolek losuje serwer, koło (KoloOcen) go odgrywa;
-- pudło kończy próbę bez zmian w przedmiocie (płaci się tylko za rolki, które się odbyły)
function K.ulepszenie(uid: string): any
	local w = wolaj("Kuznia", "ulepszenie", uid)
	if w.ok and w.przedmiot then
		w.przedmiot = egzemplarzOkna(w.przedmiot)
	end
	return w
end

function K.ulepsz(uid: string, statystyka: string, ocena: string): any
	local w = wolaj("Kuznia", "ulepsz", uid, statystyka, ocena)
	if w.ok and w.przedmiot then
		w.przedmiot = egzemplarzOkna(w.przedmiot)
	end
	return w
end

-- zniszczony egzemplarz: znika z pamięci dostawcy (synchronizacja EQ nie próbuje go zakładać)
local zapomniane: { [string]: boolean } = {}
function K.zapomnij(uid: string)
	egzPoUid[uid] = nil
	zapomniane[uid] = true
end

function K.zaloz(uid: string): any
	return wolaj("Kuznia", "zaloz", uid)
end

function K.zdejmij(uid: string): any
	return wolaj("Kuznia", "zdejmij", uid)
end

------------------------------------------------------------ enchanter
local E: any = {}
K.enchanter = E
local listaEnchantera: { any } = {}
local zakleciaSerwera: { any } = {}

function E.stan(): any
	local w = wolaj("Enchanter", "stan")
	if not w.ok and w.powod ~= "nieczynna" then -- jedno ponowienie (np. profil jeszcze się wczytuje)
		task.wait(0.5)
		w = wolaj("Enchanter", "stan")
	end
	if not w.ok then
		listaEnchantera = {}
		return { ok = false, tekst = w.tekst, przedmioty = {} }
	end
	listaEnchantera = {}
	for _, e in ipairs(w.przedmioty or {}) do
		local egz = egzemplarzOkna(e)
		egz.koszt = e.koszt
		table.insert(listaEnchantera, egz)
	end
	zakleciaSerwera = w.zaklecia or {}
	return { ok = true, przedmioty = listaEnchantera, rybki = w.rybki }
end

function E.zaklnij(indeks: number): any
	local egz = listaEnchantera[indeks]
	if not egz or not egz.uid then
		return { ok = false, tekst = "Put a weapon on the table" }
	end
	local w = wolaj("Enchanter", "zaklnij", egz.uid)
	if not w.ok then
		return w
	end
	local z, tier = zaklecieOkna(w.zaklecie)
	egz.zaklecie, egz.tierZaklecia = z, tier
	-- taśma bębna: zaklęcia, które serwer może wylosować (równe wagi — wynik i tak podaje serwer)
	local szanse = {}
	for _, zs in ipairs(zakleciaSerwera) do
		szanse[zs.id] = 1 / math.max(1, #zakleciaSerwera)
	end
	return { ok = true, zaklecie = z, tier = tier, szanse = szanse, koszt = w.koszt, rybki = w.rybki }
end

function E.cenaSprzedazy(_p: any): number?
	return nil -- sprzedaż za Rybki (D-197) jeszcze bez serwera
end

function E.sprzedaj(_i: number): any
	return { ok = false, tekst = "Selling comes soon" }
end

------------------------------------------------------------ ekwipunek: egzemplarze z serwera w EQ, zakładanie przez serwer
local SLOT_EQ = "Slot_"
local wSlocie: { [string]: boolean } = {} -- uid → czy serwer ma go jako założony (ostatnia znana prawda)

local function gdzieWEq(Stan: any, uid: string): string?
	for slot, v in pairs(Stan.equip) do
		if v == uid then
			return slot
		end
	end
	return nil
end

-- Profil gracza jeszcze się wczytuje (atrybut StanGraczaWczytany = false, serwer kuźni odpowiada „nieczynna”). Po
-- ponownym wejściu blokada poprzedniej sesji to nawet ok. 45 s z ponowieniami, a okno kuźni próbuje tylko 10 × 3 s —
-- potem EQ ruszało bez egzemplarzy kuźni (#38). Czekamy na koniec wczytania, najwyżej CZEKAJ_NA_PROFIL s.
local CZEKAJ_NA_PROFIL = 120
local function profilSieWczytuje(): boolean
	local gracz = game:GetService("Players").LocalPlayer
	return gracz ~= nil and gracz:GetAttribute("StanGraczaWczytany") == false
end

-- wczytuje egzemplarze serwera do EQ: każdy w plecaku albo — gdy założony — w swoim slocie
function K.wczytajDoEkwipunku(Stan: any): boolean
	stanEq = Stan
	local st = K.stan()
	if not st.ok and profilSieWczytuje() then
		local t0 = os.clock()
		while profilSieWczytuje() and os.clock() - t0 < CZEKAJ_NA_PROFIL do
			task.wait(1)
		end
		st = K.stan()
	end
	if not st.ok then
		return false
	end
	local zmiana = false
	for _, egz in ipairs(st.przedmioty) do
		local uid = Stan.zKuzni(egz, true)
		if uid then
			wSlocie[uid] = egz.zalozony
			local slotEq = SLOT_EQ .. tostring(egz.slot)
			if egz.zalozony and Stan.equip[slotEq] ~= uid then
				Stan.wyjmij(uid)
				local tam = Stan.equip[slotEq]
				Stan.equip[slotEq] = uid
				if tam then
					Stan.doPlecaka(tam)
				end
				zmiana = true
			end
		end
	end
	K.ekwipunekGotowy = true
	Stan.zmieniono()
	return zmiana
end

--[[
	Po każdej zmianie EQ stan okna jest PRAWDĄ dla walki (Paweł 2.12: „po ściągnięciu przedmiotu statystyki zostają —
	przedmiot daje premię tylko, gdy jest założony”). Premie liczą dwa serwery, które o EQ nic nie wiedzą:
	- kowal (swiat/kowal_proba) — z „stroju” przymierzalni (atrybut StrojProba_<klasa>, zmienia go tylko
	  Workspace/StrojeProba/Zdalne/ZmienStroj: "zaloz", klasa, id · "zdejmij", klasa, slot), po zmianie stroju sam
	  przelicza Modyfikatory;
	- kuźnia (swiat/kuznia) — z założonych egzemplarzy ("zaloz" / "zdejmij"); egzemplarz liczy się jako różnica wobec
	  przedmiotu kowala w tym slocie, więc gdy slot zajmuje egzemplarz, przedmiot kowala schodzi ze stroju.
	Dla każdego slotu EQ: co leży w oknie → przedmiot kowala w stroju (albo pusto) i egzemplarz kuźni (albo pusto).
	Broń startowa z Shared.Items ma w stroju swój odpowiednik kowala (Stan.bazowaBronKowala). Odmowa serwera kuźni cofa
	egzemplarz do plecaka.
]]
local SLOTY_EQ = { "Weapon", "OffHand", "Helmet", "Chest", "Gloves", "Boots", "Belt", "Amulet", "Ring", "Trinket" }
local KLASY_STROJU = { Warrior = "wojownik", Scout = "zwiadowca", Mage = "mag" }

local function zmienStroj(...): any
	local k = workspace:FindFirstChild("StrojeProba")
	local z = k and k:FindFirstChild("Zdalne")
	local f = z and z:FindFirstChild("ZmienStroj")
	if not (f and f:IsA("RemoteFunction")) then
		return { ok = false, powod = "brak_przymierzalni" }
	end
	local odstep = os.clock() - (ostatnie.ZmienStroj or 0)
	if odstep < 0.15 then
		task.wait(0.15 - odstep)
	end
	ostatnie.ZmienStroj = os.clock()
	local ok, w = pcall(f.InvokeServer, f, ...)
	return if ok and type(w) == "table" then w else { ok = false, powod = "blad" }
end

function K.synchronizujEkwipunek(Stan: any, napis: ((string) -> ())?)
	local Players = game:GetService("Players")
	local gracz = Players.LocalPlayer
	local wyslanyStroj: { [string]: string } = {} -- slot → id kowala albo "" (ostatnio potwierdzone przez serwer)
	local trwa, ponownie = false, false

	local function idKowala(id: string?): string?
		if not id or egzPoUid[id] then
			return nil
		end
		local d = Stan.definicja(id)
		if not d then
			return nil
		end
		if d.kowal then
			return id
		end
		if d.bizuteria then -- biżuterię zakłada serwer biżuterii (BizuteriaEkwipunek), nie przymierzalnia
			return nil
		end
		-- broń startowa z Shared.Items → bazowa broń kowala; reszta Shared.Items ma te same id co katalog kowala
		if d.slot == "Weapon" and Stan.bazowaBronKowala then
			return Stan.bazowaBronKowala
		end
		return id
	end

	local function sprawdz()
		if trwa then
			ponownie = true
			return
		end
		-- dopóki EQ nie wczytało przedmiotów kowala i egzemplarzy kuźni, jego puste sloty nic nie znaczą
		if not Stan.ofertaWczytana or not K.ekwipunekGotowy then
			return
		end
		trwa = true
		repeat
			ponownie = false
			local klasa = KLASY_STROJU[tostring(gracz:GetAttribute("Class"))]
			for _, slot in ipairs(SLOTY_EQ) do
				local id = Stan.equip["Slot_" .. slot]
				local uid = if id and egzPoUid[id] then id else nil
				local chceKowala = idKowala(id) or ""
				-- kowal ma w stroju przedmiot, którego Stan.zKowala nie wpuścił do slotu z egzemplarzem (#38) — slot jeszcze raz
				local doPoprawy = Stan.strojDoPoprawy
				if doPoprawy and doPoprawy[slot] then
					doPoprawy[slot] = nil
					wyslanyStroj[slot] = nil
				end
				-- 1) strój kowala: przedmiot kowala albo pusto (egzemplarz kuźni zastępuje go w walce)
				if klasa and wyslanyStroj[slot] ~= chceKowala then
					local w = if chceKowala ~= "" then zmienStroj("zaloz", klasa, chceKowala) else zmienStroj("zdejmij", klasa, slot)
					if w.ok or w.powod == "nieznany_przedmiot" or w.powod == "czesc_zbroi" then
						wyslanyStroj[slot] = chceKowala -- przedmiot spoza przymierzalni (np. amulet testowy) — nie ponawiamy
					end
				end
				-- 2) kuźnia: egzemplarz w slocie albo zdjęty
				for u in pairs(egzPoUid) do
					local e = egzPoUid[u]
					if e.slot == slot then
						local ma = u == uid
						if ma ~= (wSlocie[u] == true) then
							local w = if ma then K.zaloz(u) else K.zdejmij(u)
							if w.ok then
								wSlocie[u] = ma
							elseif ma then
								-- odmowa (inna klasa, za niski poziom…): egzemplarz wraca do plecaka
								Stan.wyjmij(u)
								Stan.doPlecaka(u)
								Stan.zmieniono()
								if napis then
									napis(w.tekst or "Cannot equip this item")
								end
							end
						end
					end
				end
			end
		until not ponownie
		trwa = false
		zsynchronizowano:Fire()
	end
	Stan.Zmiana.Event:Connect(function()
		task.defer(sprawdz)
	end)
	task.defer(sprawdz) -- pierwsze uzgodnienie: to, co widać w EQ, staje się stanem walki
	-- łup składników po wygranej walce: serwer kuźni podbija licznik na swoim kontenerze i zapisuje „gracz:gatunek:id+n”
	stanEq = Stan
	task.spawn(function()
		local kuznia = workspace:WaitForChild("Kuznia", 60)
		if not kuznia then
			return
		end
		kuznia:GetAttributeChangedSignal("LicznikSkladnikow"):Connect(function()
			task.wait(0.6) -- OstatniLup dochodzi tuż po liczniku
			local lup = kuznia:GetAttribute("OstatniLup")
			if type(lup) == "string" and string.sub(lup, 1, #gracz.Name + 1) == gracz.Name .. ":" then
				K.stan() -- odczyt stanu sam odświeża stosy w EQ
			end
		end)
	end)
end

return K
