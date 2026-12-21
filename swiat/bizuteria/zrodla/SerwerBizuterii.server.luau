--[[ SerwerBizuterii — biżuteria z sakiew u maga (D-271, Paweł 11.12.2026). Serwer rozstrzyga wszystko.
	Profil: StanGracza/Sygnaly/DanePakietu, pakiet D.stan.pakiet ("bizuteria") — egzemplarze, założone, odkryte, darmowe.
	Rybki: Sygnaly/WydajZloto (źródło D.stan.zrodloWydatku, cel D.stan.celWydatku) PO losowaniu w pamięci, PRZED zapisem —
	odmowa płatności = nic się nie zmienia. Duplikat po +5 obniża cenę otwarcia o połowę ceny swojej sakwy.
	Walka: Sygnaly/Modyfikatory ("ustaw", gracz, D.stan.zrodloModyfikatorow) — statystyki założonych sztuk (z plusem)
	i premie do łupu (Rybki, XP). Premie ⚙ (Karol 21.12, zadanie: premie ⚙ biżuterii w walce) idą w polu premie
	(modyfikatory silnika walki: obrażenia, krytyk, unik, pełna mana, podpalenie przy krytyku, leczenie raz na walkę).
	Strażnicy: Sygnaly/WynikWalki serwerów potworów — wygrana ze Strażnikiem krainy = jedna darmowa sakwa.
	D-281 (Paweł 15.12.2026): JEDNA sakwa zamiast sakiew krain. Pula = sztuki odblokowanych krain: Las od początku,
	reszta, gdy gracz ma atrybut D.krainy[k].atrybut == true (PokonalStraznikaLasu → Bagno, PokonalStraznikaBagna →
	Dżungla — to samo źródło co teleport, swiat/teleport_chmury/krainy.json; atrybuty ustawiają serwery pasów krain
	i przywraca je zapis postępu przed StanGraczaWczytany). Kraina sztuki losowana z puli (L.losujKraine), cena sakwy
	= najwyższa cena odblokowanej krainy (L.cenaSakwy, robocze).

	ReplicatedStorage/Bizuteria (RemoteFunction, tworzy ten skrypt):
		InvokeServer("stan")                 → widok: katalog, kolekcja, egzemplarze, sakwa = { nazwa, cena, darmowe,
		                                        krainy = { {id, nazwa, odblokowana, warunek?} } }, szanse, rybki
		InvokeServer("otworz", ile)          → { ok, wyniki = { {uid?, id, nazwa, typ, rzadkosc, kraina, plus, nowy,
		                                        polaczono, zwrot, statystyki} }, koszt, zwrot, rybki, darmowe } | odmowa
		                                        ile ∈ D.otwarcia.ile; tylko przy magu
		InvokeServer("darmowa")              → jak "otworz" dla jednej darmowej sakwy (od Strażnika)
		InvokeServer("zaloz", uid) / ("zdejmij", uid | slot) → { ok, zalozone, egzemplarze }
		InvokeServer("sprzedaj", uidy, potwierdzam?) → { ok, zloto, sprzedane = { uid }, odmowy = { [uid] = powod },
		                                        tekst?, rybki? } — D-277 (Paweł 15.12.2026): sprzedaż wielu sztuk naraz,
		                                        w dowolnym miejscu; cenę liczy serwer (L.cenaSprzedazy, pole `cena`
		                                        każdego egzemplarza w widoku „stan”); ok = true, gdy poszła co najmniej
		                                        jedna. Powody: nie_masz, zalozony, potwierdz (Epic+, plus ≥ 1 albo ocena
		                                        S+ bez potwierdzam == true), za_duzo (ponad D.sprzedaz.maksNaRaz uid albo
		                                        kwotaMaks), zajety, za_szybko, nieczynna, zle_argumenty, blad — odmowa
		                                        całego żądania ma ten sam kształt. Zapis profilu bez sztuk → Rybki przez
		                                        StanGracza/Sygnaly/Pety("przychod") → gdy się nie uda, stara tabela wraca.
		InvokeServer("ulepszenie", uid)      → { ok, przedmiot, statystyki = { { id, ocena, wartosc, cele = { { ocena, szansa,
		                                        rolek, kosztMaks, potem } } } }, oceny, szanse, kosztRolki, start, rybki }
		InvokeServer("ulepsz", uid, stat, cel) → { ok, sukces, przebieg = { { z, na, szansa, los, trafiona } }, koszt,
		                                        rybki, przedmiot, obecna, teraz, potem, kosztRolki } — D-292 (Karol
		                                        16.12.2026): ulepszanie ocen statystyk biżuterii na kole, jak UPGRADE
		                                        u kowala (te same liczby koła co kuźnia); „ulepsz” tylko przy magu; Rybki
		                                        przez WydajZloto (cel D.stan.celUlepszenia) PRZED zapisem; pudło kończy
		                                        próbę bez zmian w sztuce. Powody odmowy: nie_masz, zla_statystyka,
		                                        zla_ocena, ocena_maks, ocena_nie_wyzsza, za_daleko_mag, za_malo_rybek.
		odmowa = { ok = false, powod, tekst } (tekst po angielsku). Limit 1 zapytanie na D.limity.odstepS s.
]]
if not game:GetService("RunService"):IsStudio() then
	script.Parent:Destroy()
	return
end

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local HS = game:GetService("HttpService")

local kontener = script.Parent
local moduly = kontener:WaitForChild("Moduly")
local D = require(moduly:WaitForChild("DaneBizuterii"))
local L = require(moduly:WaitForChild("LogikaBizuterii"))
local S = D.stan
local T = D.teksty
local P = D.prefiks
local los = Random.new()

local okL, nL, zleL = L.sprawdzPrzypadki(D)
kontener:SetAttribute("ZgodnoscLogiki", if okL then string.format("ok %d", nL) else "BŁĄD: " .. table.concat(zleL, ", "))
if not okL then
	warn(P .. "logika ≠ przypadki wzorcowe: " .. table.concat(zleL, ", "))
end

local rf = RS:FindFirstChild(D.zdalna)
if rf ~= nil and (not rf:IsA("RemoteFunction") or rf:GetAttribute("Wygenerowane") ~= true) then
	warn(P .. "ReplicatedStorage/" .. D.zdalna .. " istnieje i nie jest nasze — biżuteria nieczynna")
	kontener:SetAttribute("Stan", "konflikt nazwy w ReplicatedStorage")
	return
end
if rf == nil then
	rf = Instance.new("RemoteFunction")
	rf.Name = D.zdalna
	rf:SetAttribute("Wygenerowane", true)
	rf:SetAttribute("Zrodlo", "swiat/bizuteria")
	rf.Parent = RS
end

local stany = {} -- [gracz] = { dane, zajety, modNapis }
local ostatnie = {}
local liczniki = { LicznikOtwarc = 0, LicznikOdmow = 0, LicznikDarmowych = 0, LicznikPolaczen = 0, LicznikSprzedazy = 0,
	SprzedanychSztuk = 0 }

local function dolicz(nazwa, ile)
	liczniki[nazwa] = (liczniki[nazwa] or 0) + (ile or 1)
	kontener:SetAttribute(nazwa, liczniki[nazwa])
end

------------------------------------------------------------------ styk ze stanem gracza
local function sygnalStanu(nazwa)
	local k = workspace:FindFirstChild(S.kontener)
	if not k or k:GetAttribute(S.atrybutGotowosci) ~= true then
		return nil
	end
	local s = k:FindFirstChild("Sygnaly")
	local f = s and s:FindFirstChild(nazwa)
	if f and f:IsA("BindableFunction") then
		return f
	end
	return nil
end

local function wolaj(f, a, b, c, d)
	if not f then
		return false, nil
	end
	local ok, w = pcall(function()
		return f:Invoke(a, b, c, d)
	end)
	if not ok then
		warn(P .. "błąd sygnału " .. f.Name .. ": " .. tostring(w))
		return false, nil
	end
	return true, w
end

local function zaladuj(gracz)
	local st = stany[gracz]
	if st then
		return st
	end
	if gracz:GetAttribute(S.atrybutWczytania) == false or gracz.Parent ~= Players then
		return nil
	end
	local ok, v = wolaj(sygnalStanu(S.danePakietu), "czytaj", gracz, S.pakiet)
	if not ok then
		return nil
	end
	st = { dane = L.czyste(D, v), zajety = false, modNapis = nil }
	stany[gracz] = st
	return st
end

local function zapisz(gracz, st, dane)
	local ok, w = wolaj(sygnalStanu(S.danePakietu), "zapisz", gracz, S.pakiet, dane)
	if ok and type(w) == "table" and w.ok == true then
		st.dane = dane
		return true
	end
	warn(P .. "zapis biżuterii odrzucony: " .. tostring(type(w) == "table" and w.powod or w))
	return false
end

local function publikujMod(gracz)
	local st = stany[gracz]
	if not st then
		return
	end
	local m = L.mod(D, st.dane)
	local napis = if next(m) == nil then "" else HS:JSONEncode(m)
	if napis == st.modNapis then
		return
	end
	local f = sygnalStanu(S.modyfikatory)
	if not f then
		return
	end
	local ok, w
	if napis == "" then
		ok, w = wolaj(f, "usun", gracz, S.zrodloModyfikatorow)
	else
		ok, w = wolaj(f, "ustaw", gracz, S.zrodloModyfikatorow, m)
		-- Karol 21.12 (zadanie: premie ⚙ biżuterii w walce): starszy StanGracza nie zna pola premie — wtedy wpis bez
		-- premii ⚙ (statystyki i łup działają dalej), z ostrzeżeniem
		if not (ok and type(w) == "table" and w.ok == true) and m.premie ~= nil then
			warn(P .. "Modyfikatory nie przyjęły premii ⚙ biżuterii (" .. tostring(type(w) == "table" and w.powod or w)
				.. ") — wpis bez nich")
			local bez = {}
			for k, v in m do
				if k ~= "premie" then
					bez[k] = v
				end
			end
			ok, w = wolaj(f, "ustaw", gracz, S.zrodloModyfikatorow, bez)
		end
	end
	if ok and type(w) == "table" and w.ok == true then
		st.modNapis = napis
		kontener:SetAttribute("OstatnieModyfikatory", gracz.Name .. ":" .. napis)
	else
		warn(P .. "Modyfikatory odrzuciły wpis biżuterii: " .. tostring(type(w) == "table" and w.powod or w))
	end
end

------------------------------------------------------------------ pula sakwy (D-281)
-- krainy odblokowane dla gracza: atrybuty z D.krainy[k].atrybut (PokonalStraznika…) → L.odblokowane
local function krainyGracza(gracz)
	local atr = {}
	for _, k in D.kolejnoscKrain do
		local a = D.krainy[k].atrybut
		if type(a) == "string" then
			atr[a] = gracz:GetAttribute(a) == true
		end
	end
	return L.odblokowane(D, atr)
end

------------------------------------------------------------------ widoki dla okna
local function widokPremii(Pz)
	if Pz.premia == nil then
		return nil
	end
	-- Karol 21.12 (zadanie: premie ⚙ biżuterii w walce): premia ⚙ działa, gdy dane.py przemapował ją na modyfikatory
	-- silnika (pole premie); bez tego okno dopisuje „(soon)”
	return { tekst = Pz.premia.tekst, aktywna = Pz.premia.silnik == nil or Pz.premia.premie ~= nil }
end

local function widokEgzemplarza(st, e)
	local Pz = D.przedmioty[e.id]
	local zal = false
	for _, uid in st.dane.zalozone do
		if uid == e.uid then
			zal = true
		end
	end
	return { uid = e.uid, id = e.id, nazwa = Pz.nazwa, typ = Pz.typ, rzadkosc = Pz.rzadkosc, kraina = e.kraina,
		plus = e.plus, statystyki = L.wartosci(D, e), zalozony = zal, premia = widokPremii(Pz), kiedy = e.kiedy,
		-- D-277: cena sprzedaży w Rybkach (liczy serwer) i czy sprzedaż wymaga potwierdzenia
		cena = L.cenaSprzedazy(D, e), potwierdz = L.potwierdzSprzedaz(D, e) }
end

local function rybki(gracz)
	local v = gracz:GetAttribute(S.atrybutZlota)
	return if type(v) == "number" then math.floor(v) else 0
end

local function widok(gracz, st)
	local katalog = {}
	for _, pid in D.kolejnoscPrzedmiotow do
		local Pz = D.przedmioty[pid]
		table.insert(katalog, { id = pid, nazwa = Pz.nazwa, typ = Pz.typ, rzadkosc = Pz.rzadkosc, stat = Pz.stat,
			premia = widokPremii(Pz), odkryty = st.dane.odkryte[pid] == true })
	end
	local pula = krainyGracza(gracz)
	local otwarte = {}
	for _, k in pula do
		otwarte[k] = true
	end
	local krainy = {}
	for _, k in D.kolejnoscKrain do
		local K = D.krainy[k]
		table.insert(krainy, { id = k, nazwa = K.nazwa, odblokowana = otwarte[k] == true,
			warunek = if otwarte[k] then nil else K.warunek })
	end
	local sakwa = { nazwa = D.sakwa.nazwa, cena = L.cenaSakwy(D, pula), darmowe = st.dane.darmowe, krainy = krainy,
		najwyzsza = pula[#pula] }
	local egz = {}
	for _, e in st.dane.egzemplarze do
		table.insert(egz, widokEgzemplarza(st, e))
	end
	local szanse = {}
	for _, r in D.rzadkosci.kolejnosc do
		table.insert(szanse, { rzadkosc = r, procent = D.rzadkosci.szanse[r] })
	end
	return { ok = true, rybki = rybki(gracz), sakwa = sakwa, ile = D.otwarcia.ile, placone = D.otwarcia.placone,
		gwarancja = D.otwarcia.gwarancja, szanse = szanse, katalog = katalog, egzemplarze = egz,
		zalozone = st.dane.zalozone, laczenie = { maks = D.laczenie.maks, procent = D.laczenie.procentNaPoziom },
		sloty = D.sloty, otwarc = st.dane.otwarc,
		sprzedaz = { maksNaRaz = D.sprzedaz.maksNaRaz, potwierdzOd = D.sprzedaz.potwierdzOd,
			potwierdzOcenaOd = D.sprzedaz.potwierdzOcenaOd, potwierdzPlusOd = D.sprzedaz.potwierdzPlusOd } }
end

local function odmowa(powod, extra)
	dolicz("LicznikOdmow")
	local w = { ok = false, powod = powod, tekst = T[powod] or T.blad }
	if extra then
		for k, v in extra do
			w[k] = v
		end
	end
	return w
end

local function punktMaga()
	local M = D.mag
	local k = workspace:FindFirstChild(M.kontener)
	local g = k and k:FindFirstChild(M.grupa)
	local i = g and g:FindFirstChild("_Interakcja")
	local c = i and i:FindFirstChild(M.czesc)
	if c and c:IsA("BasePart") then
		return c.Position
	end
	return Vector3.new(M.zapas[1], M.zapas[2], M.zapas[3])
end

local function przyMagu(gracz)
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not hrp or not hrp:IsA("BasePart") then
		return false
	end
	return (hrp.Position - punktMaga()).Magnitude <= D.mag.odlegloscSt
end

------------------------------------------------------------------ otwieranie sakiew
local function otworz(gracz, st, ile, darmowa, ziarno)
	local dozw = false
	for _, n in D.otwarcia.ile do
		if n == ile then
			dozw = true
		end
	end
	if not dozw or (darmowa and ile ~= 1) then
		return odmowa("zle_argumenty")
	end
	local r = if ziarno ~= nil then Random.new(ziarno) else los
	local losy = {}
	for i = 1, 6 * ile do
		losy[i] = r:NextNumber()
	end
	local dane = st.dane
	if darmowa then
		local okD, w = L.uzyjDarmowej(D, dane)
		if not okD then
			return odmowa("zle_argumenty")
		end
		dane = w
	end
	local pula = krainyGracza(gracz)
	local nowe, wyniki, zwrot = L.otworz(D, dane, pula, ile, losy, os.time())
	local koszt = if darmowa then 0 else math.max(0, L.koszt(D, pula, ile) - zwrot)
	local zostalo = rybki(gracz)
	if koszt > 0 then
		local okW, w = wolaj(sygnalStanu(S.wydaj), gracz, { ile = koszt, zrodlo = S.zrodloWydatku, cel = S.celWydatku })
		if not okW or type(w) ~= "table" then
			return odmowa("nieczynna")
		end
		if w.ok ~= true then
			if w.powod == "za_malo" then
				local brak = if type(w.brakuje) == "number" then w.brakuje else koszt
				return odmowa("za_malo_rybek", { brakuje = brak, koszt = koszt, tekst = string.format(T.za_malo_rybek, brak) })
			end
			return odmowa("blad", { powodStanu = w.powod })
		end
		zostalo = if type(w.zloto) == "number" then w.zloto else rybki(gracz)
	end
	if not zapisz(gracz, st, nowe) then
		warn(P .. gracz.Name .. ": zapis po otwarciu nieudany (koszt " .. koszt .. ")")
		return odmowa("blad")
	end
	local wid = {}
	for _, x in wyniki do
		local e = if x.uid ~= nil then L.egzemplarz(nowe, x.uid) else nil
		local Pz = D.przedmioty[x.id]
		local v = { uid = x.uid, id = x.id, nazwa = Pz.nazwa, typ = Pz.typ, rzadkosc = x.rzadkosc, kraina = x.kraina,
			plus = x.plus or 0, nowy = x.nowy, polaczono = x.polaczono, zwrot = x.zwrot, premia = widokPremii(Pz) }
		v.statystyki = if e ~= nil then L.wartosci(D, e) else L.wartosci(D, { id = x.id, kraina = x.kraina, oceny = x.oceny, plus = 0 })
		if x.polaczono then
			dolicz("LicznikPolaczen")
		end
		table.insert(wid, v)
	end
	dolicz(if darmowa then "LicznikDarmowych" else "LicznikOtwarc", ile)
	-- D-280 (15.12.2026): quest „Open a jewelry pouch” — src/server/Questy.server.luau (ServerStorage.QuestPostep)
	pcall(function() game:GetService("ServerStorage").QuestPostep:Fire(gracz, "sakwy", ile) end)
	kontener:SetAttribute("OstatnieOtwarcie", string.format("%s:%s:x%d:%d", gracz.Name, pula[#pula], ile, koszt))
	publikujMod(gracz)
	return { ok = true, wyniki = wid, koszt = koszt, zwrot = zwrot, rybki = zostalo, darmowe = nowe.darmowe }
end

local function napisOk(v, maks)
	return type(v) == "string" and #v >= 1 and #v <= maks
end

------------------------------------------------------------------ sprzedaż (D-277, Paweł 15.12.2026)
local SP = D.sprzedaz

-- lista uid od klienta → napisy 1..16 znaków w kolejności; nil = nie lista albo absurdalnie długa (całe „za_duzo”)
local function listaUid(uidy)
	if type(uidy) ~= "table" then
		return nil
	end
	local w, n = {}, 0
	for _, u in uidy do
		n += 1
		if n > 4 * SP.maksNaRaz then
			return nil
		end
		if napisOk(u, 16) then
			table.insert(w, u)
		end
	end
	return w
end

local function tekstSprzedazy(powod)
	return SP.teksty[powod] or T[powod] or T.blad
end

-- odmowa całego żądania w kształcie odpowiedzi sprzedaży: każdy uid z listy dostaje ten sam powód
local function formaSprzedazy(w, uidy)
	local odmowy = {}
	for _, u in listaUid(uidy) or {} do
		odmowy[u] = w.powod
	end
	w.zloto = 0
	w.sprzedane = {}
	w.odmowy = odmowy
	w.tekst = tekstSprzedazy(w.powod)
	return w
end

local function pierwszaOdmowa(uidy, odmowy)
	for _, u in uidy do
		if odmowy[u] ~= nil then
			return odmowy[u]
		end
	end
	return nil
end

-- L.sprzedaz (blokady, ceny, nowa tabela) → zapis profilu bez sztuk → Rybki przez StanGracza (Pety „przychod”) →
-- gdy przychód się nie uda, stara tabela wraca do profilu. Sprzedana sztuka nigdy nie jest założona (Modyfikatory bez zmian).
local function sprzedaj(gracz, st, uidy, potwierdzam)
	local w = L.sprzedaz(D, st.dane, uidy, potwierdzam)
	local function odmowaSprzedazy(powod, dodatki)
		for _, u in w.sprzedane do
			w.odmowy[u] = powod
		end
		dolicz("LicznikOdmow")
		local o = { ok = false, powod = powod, tekst = tekstSprzedazy(powod), zloto = 0, sprzedane = {}, odmowy = w.odmowy }
		for k, v in dodatki or {} do
			o[k] = v
		end
		return o
	end
	if #w.sprzedane == 0 then
		return odmowaSprzedazy(pierwszaOdmowa(uidy, w.odmowy) or "nie_masz")
	end
	local stare = st.dane
	if not zapisz(gracz, st, w.dane) then
		return odmowaSprzedazy("blad")
	end
	local okP, p = wolaj(sygnalStanu(S.pety), "przychod", gracz, { ile = w.suma, zrodlo = S.zrodloPrzychodu,
		cel = S.celSprzedazy })
	if not okP or type(p) ~= "table" or p.ok ~= true then
		if not zapisz(gracz, st, stare) then
			warn(P .. string.format("%s: Rybki za sprzedaż (%d) nie doszły i nie udało się przywrócić %d sztuk",
				gracz.Name, w.suma, #w.sprzedane))
		end
		return odmowaSprzedazy("nieczynna", { powodStanu = if type(p) == "table" then p.powod else nil })
	end
	dolicz("LicznikSprzedazy")
	dolicz("SprzedanychSztuk", #w.sprzedane)
	-- D-280 (15.12.2026): quest „Sell an item” — src/server/Questy.server.luau (ServerStorage.QuestPostep)
	pcall(function() game:GetService("ServerStorage").QuestPostep:Fire(gracz, "sprzedaz", #w.sprzedane) end)
	kontener:SetAttribute("OstatniaSprzedaz", string.format("%s:%d szt.:+%d", gracz.Name, #w.sprzedane, w.suma))
	local powod = pierwszaOdmowa(uidy, w.odmowy)
	return { ok = true, zloto = w.suma, sprzedane = w.sprzedane, odmowy = w.odmowy,
		tekst = if powod ~= nil then tekstSprzedazy(powod) else nil, rybki = p.zloto }
end

------------------------------------------------------------------ ulepszanie ocen na kole (D-292, Karol 16.12.2026)
-- „W upgraderze powinno też dać się upgradować pierścienie i ich statystyki. Ale to u maga powinien być ten upgrader —
-- takie samo UI może być jak u kowala.” Plany każdej statystyki sztuki (obecna ocena, cele z szansą, liczbą rolek,
-- kosztem i wartością po) i samo ulepszenie: losy na serwerze, Rybki przed zapisem, pudło = bez zmian w sztuce.
local function planyUlepszenia(gracz, st, uid)
	local e = if napisOk(uid, 16) then L.egzemplarz(st.dane, uid) else nil
	if e == nil then
		return odmowa("nie_masz")
	end
	local K = D.oceny.kolejnosc
	local staty = {}
	for _, x in L.wartosci(D, e) do
		local cele = {}
		local io = 1
		for i = 1, #K do
			if K[i] == x.ocena then
				io = i
			end
		end
		for i = io + 1, #K do
			local ok, pl = L.planUlepszenia(D, st.dane, uid, x.s, K[i])
			if ok then
				table.insert(cele, { ocena = K[i], szansa = pl.szansa, rolek = #pl.kroki, kosztMaks = pl.kosztMaks, potem = pl.potem })
			end
		end
		table.insert(staty, { id = x.s, ocena = x.ocena, wartosc = x.wartosc + x.plus, cele = cele })
	end
	return { ok = true, przedmiot = widokEgzemplarza(st, e), statystyki = staty, oceny = K, szanse = D.oceny.szansaAwansu,
		kosztRolki = D.oceny.kosztRolki[e.kraina], start = D.oceny.start, rybki = rybki(gracz) }
end

local function ulepsz(gracz, st, uid, stat, cel, ziarno)
	local okP, pl = L.planUlepszenia(D, st.dane, uid, stat, cel)
	if not okP then
		return odmowa(pl)
	end
	local r = if ziarno ~= nil then Random.new(ziarno) else los
	local losy = {}
	for i = 1, #pl.kroki do
		losy[i] = r:NextNumber()
	end
	local nowe, sukces, przebieg = L.ulepsz(D, st.dane, pl, losy)
	local koszt = pl.kosztRolki * #przebieg
	if (rybki(gracz)) < pl.kosztMaks then
		local brak = pl.kosztMaks - rybki(gracz)
		return odmowa("za_malo_rybek", { brakuje = brak, koszt = pl.kosztMaks, tekst = string.format(T.za_malo_rybek, brak) })
	end
	local zostalo = rybki(gracz)
	if koszt > 0 then
		local okW, w = wolaj(sygnalStanu(S.wydaj), gracz, { ile = koszt, zrodlo = S.zrodloWydatku, cel = S.celUlepszenia })
		if not okW or type(w) ~= "table" then
			return odmowa("nieczynna")
		end
		if w.ok ~= true then
			if w.powod == "za_malo" then
				local brak = if type(w.brakuje) == "number" then w.brakuje else koszt
				return odmowa("za_malo_rybek", { brakuje = brak, koszt = koszt, tekst = string.format(T.za_malo_rybek, brak) })
			end
			return odmowa("blad", { powodStanu = w.powod })
		end
		zostalo = if type(w.zloto) == "number" then w.zloto else rybki(gracz)
	end
	if sukces then
		if not zapisz(gracz, st, nowe) then
			warn(P .. string.format("%s zapłacił %d, ale zapis ulepszenia biżuterii się nie udał", gracz.Name, koszt))
			return odmowa("blad")
		end
		publikujMod(gracz)
		-- D-280: quest ulepszenia (ocena docelowa) — ten sam licznik co udane ulepszenie u kowala
		pcall(function() game:GetService("ServerStorage").QuestPostep:Fire(gracz, "ocena_" .. tostring(cel), 1) end)
	end
	dolicz("LicznikUlepszen")
	kontener:SetAttribute("OstatnieUlepszenie", string.format("%s:%s:%s>%s:%s", gracz.Name, tostring(uid), tostring(stat),
		tostring(cel), if sukces then "ok" else "pudlo"))
	local e = L.egzemplarz(st.dane, uid)
	return { ok = true, sukces = sukces, przebieg = przebieg, koszt = koszt, rybki = zostalo, obecna = pl.obecna,
		teraz = pl.teraz, potem = pl.potem, kosztRolki = pl.kosztRolki, przedmiot = if e then widokEgzemplarza(st, e) else nil }
end

local AKCJE = { stan = true, otworz = true, darmowa = true, zaloz = true, zdejmij = true, sprzedaj = true, ulepszenie = true,
	ulepsz = true }

local function prosba(gracz, akcja, a, b, c)
	local zegar = os.clock()
	if ostatnie[gracz] and zegar - ostatnie[gracz] < D.limity.odstepS then
		return odmowa("za_szybko")
	end
	ostatnie[gracz] = zegar
	if not napisOk(akcja, 16) or not AKCJE[akcja] then
		return odmowa("zla_akcja")
	end
	local st = zaladuj(gracz)
	if not st then
		return odmowa("nieczynna")
	end
	if akcja == "stan" then
		if a ~= nil then
			return odmowa("zle_argumenty")
		end
		return widok(gracz, st)
	end
	if st.zajety then
		return odmowa("zajety")
	end
	st.zajety = true
	local ok, w = pcall(function()
		if akcja == "otworz" or akcja == "darmowa" then
			-- D-281: ("otworz", ile) / ("darmowa") — bez krainy (stary kształt z krainą = zle_argumenty)
			if b ~= nil or c ~= nil or (akcja == "darmowa" and a ~= nil) then
				return odmowa("zle_argumenty")
			end
			if akcja == "otworz" and (type(a) ~= "number" or a ~= math.floor(a) or D.otwarcia.placone[tostring(a)] == nil) then
				return odmowa("zle_argumenty")
			end
			if not przyMagu(gracz) then
				return odmowa("za_daleko_mag")
			end
			return otworz(gracz, st, if akcja == "darmowa" then 1 else a, akcja == "darmowa", nil)
		end
		if akcja == "sprzedaj" then
			-- (uidy, potwierdzam?) — nic więcej; cena i blokady tylko z profilu; sprzedaż w dowolnym miejscu
			if c ~= nil or (b ~= nil and type(b) ~= "boolean") then
				return odmowa("zle_argumenty")
			end
			local uidy = listaUid(a)
			if uidy == nil then
				return odmowa(if type(a) == "table" then "za_duzo" else "zle_argumenty")
			end
			if #uidy == 0 then
				return odmowa("zle_argumenty")
			end
			return sprzedaj(gracz, st, uidy, b == true)
		end
		if akcja == "ulepszenie" then
			if b ~= nil or c ~= nil then
				return odmowa("zle_argumenty")
			end
			return planyUlepszenia(gracz, st, a)
		end
		if akcja == "ulepsz" then
			-- (uid, statystyka, ocena docelowa) — tylko przy magu (D-292)
			if not napisOk(a, 16) or not napisOk(b, 12) or not napisOk(c, 4) then
				return odmowa("zle_argumenty")
			end
			if not przyMagu(gracz) then
				return odmowa("za_daleko_mag")
			end
			return ulepsz(gracz, st, a, b, c, nil)
		end
		if akcja == "zaloz" then
			if not napisOk(a, 16) or b ~= nil then
				return odmowa("zle_argumenty")
			end
			local okZ, nowe = L.zaloz(D, st.dane, a)
			if not okZ then
				return odmowa(nowe)
			end
			if not zapisz(gracz, st, nowe) then
				return odmowa("blad")
			end
			publikujMod(gracz)
			return { ok = true, zalozone = st.dane.zalozone }
		end
		-- zdejmij
		if not napisOk(a, 16) or b ~= nil then
			return odmowa("zle_argumenty")
		end
		local okZ, nowe = L.zdejmij(D, st.dane, a)
		if not okZ then
			return odmowa(nowe)
		end
		if not zapisz(gracz, st, nowe) then
			return odmowa("blad")
		end
		publikujMod(gracz)
		return { ok = true, zalozone = st.dane.zalozone }
	end)
	st.zajety = false
	if not ok then
		warn(P .. "błąd akcji " .. tostring(akcja) .. ": " .. tostring(w))
		return odmowa("blad")
	end
	return w
end

rf.OnServerInvoke = function(gracz, akcja, a, b, c)
	local w = prosba(gracz, akcja, a, b, c)
	-- sprzedaż: każda odmowa (za_szybko, zajety, nieczynna, zle_argumenty …) w kształcie odpowiedzi sprzedaży
	if akcja == "sprzedaj" and type(w) == "table" and w.ok ~= true and w.odmowy == nil then
		local okF, f = pcall(formaSprzedazy, w, a)
		if okF then
			w = f
		end
	end
	return w
end

------------------------------------------------------------------ Strażnicy: darmowa sakwa (D-281: jedna, ta sama)
local function wygranaStraznika(gracz, info)
	if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") or type(info) ~= "table" then
		return
	end
	if info.wynik ~= "wygrana" or type(info.gatunek) ~= "string" then
		return
	end
	local kraina = D.straznicy.gatunki[info.gatunek]
	if kraina == nil then
		return
	end
	local st = zaladuj(gracz)
	if not st then
		return
	end
	for _ = 1, 50 do
		if not st.zajety then
			break
		end
		task.wait(0.1)
	end
	if zapisz(gracz, st, L.dodajDarmowa(D, st.dane)) then
		kontener:SetAttribute("OstatniaDarmowa", gracz.Name .. ":" .. kraina)
	end
end

local podlaczone = {}
local function podlaczWalki()
	for _, nazwa in D.straznicy.kontenery do
		local k = workspace:FindFirstChild(nazwa)
		local sy = k and k:FindFirstChild("Sygnaly")
		local e = sy and sy:FindFirstChild(D.straznicy.sygnal)
		if e and e:IsA("BindableEvent") and not podlaczone[e] then
			podlaczone[e] = true
			e.Destroying:Connect(function()
				podlaczone[e] = nil
			end)
			e.Event:Connect(function(gracz, info)
				local ok, blad = pcall(wygranaStraznika, gracz, info)
				if not ok then
					warn(P .. "sakwa od Strażnika: " .. tostring(blad))
				end
			end)
		end
	end
end

Players.PlayerRemoving:Connect(function(gracz)
	stany[gracz] = nil
	ostatnie[gracz] = nil
end)

------------------------------------------------------------------ dar: jedna sztuka z katalogu od innego serwera
-- Sygnaly/Dar (BindableFunction, tylko serwer; zostaje w wydaniu — haczyk gry, nie prób). 15.12.2026 (#3b): woła go
-- swiat/sekret_lasu (skrzynia za Kamieniem Powrotu, raz na gracza — flagę pilnuje tamten serwer).
--   Invoke("sztuka", gracz, { id, kraina }) → { ok = true, uid, id, nazwa, rzadkosc, nowy, plus } | odmowa
-- Sztuka jak z sakwy: oceny losowe, duplikat = +1 (najwyżej D.laczenie.maks), pełna szkatułka → odmowa pelny_plecak.
local function darSztuki(gracz, a)
	if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") or type(a) ~= "table" then
		return odmowa("zle_argumenty")
	end
	local pid, kraina = a.id, a.kraina
	local Pz = if type(pid) == "string" then D.przedmioty[pid] else nil
	if Pz == nil or type(kraina) ~= "string" or D.krainy[kraina] == nil then
		return odmowa("zle_argumenty")
	end
	local st = zaladuj(gracz)
	if not st then
		return odmowa("nieczynna")
	end
	for _ = 1, 50 do
		if not st.zajety then
			break
		end
		task.wait(0.1)
	end
	if st.zajety then
		return odmowa("zajety")
	end
	local dane = L.kopia(st.dane)
	local oc = {}
	for _, s in Pz.stat do
		oc[s] = L.ocenaZLosu(D, los:NextNumber())
	end
	local stary = L.egzemplarzId(dane, pid)
	local w = { ok = true, id = pid, nazwa = Pz.nazwa, rzadkosc = Pz.rzadkosc, nowy = stary == nil, plus = 0 }
	if stary == nil then
		if #dane.egzemplarze >= D.limity.egzemplarzeMaks then
			return odmowa("pelny_plecak")
		end
		local uid = "b" .. tostring(dane.nastepny)
		table.insert(dane.egzemplarze, { uid = uid, id = pid, kraina = kraina, oceny = oc, plus = 0, kiedy = os.time() })
		dane.nastepny = dane.nastepny + 1
		w.uid = uid
	else
		if stary.plus < D.laczenie.maks then
			stary.plus = stary.plus + 1
		end
		w.uid, w.plus = stary.uid, stary.plus
	end
	dane.odkryte[pid] = true
	st.zajety = true
	local ok = zapisz(gracz, st, dane)
	st.zajety = false
	if not ok then
		return odmowa("blad")
	end
	dolicz("LicznikDarow")
	kontener:SetAttribute("OstatniDar", gracz.Name .. ":" .. pid .. ":" .. tostring(a.zrodlo or "?"))
	publikujMod(gracz)
	return w
end

do
	local sy = kontener:WaitForChild("Sygnaly")
	local dar = sy:FindFirstChild("Dar")
	if not dar or not dar:IsA("BindableFunction") then
		dar = Instance.new("BindableFunction")
		dar.Name = "Dar"
		dar.Parent = sy
	end
	dar.OnInvoke = function(polecenie, gracz, a)
		if polecenie ~= "sztuka" then
			return odmowa("zla_akcja")
		end
		local ok, w = pcall(darSztuki, gracz, a)
		if not ok then
			warn(P .. "dar: " .. tostring(w))
			return odmowa("blad")
		end
		return w
	end
end

-- @proby
local sterowanie = kontener:FindFirstChild("Sygnaly") and kontener.Sygnaly:FindFirstChild("SterowanieSerwera")
if sterowanie and sterowanie:IsA("BindableFunction") then
	sterowanie.OnInvoke = function(polecenie, gracz, a, b, c)
		if polecenie == "zgodnosc" then
			local ok, n, zle = L.sprawdzPrzypadki(D)
			return { ok = ok, n = n, zle = zle }
		end
		if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") then
			return { ok = false, powod = "zly_gracz" }
		end
		local st = zaladuj(gracz)
		if not st then
			return { ok = false, powod = "nieczynna" }
		end
		if polecenie == "stan" then
			return widok(gracz, st)
		elseif polecenie == "otworz_ziarno" then -- (gracz, ziarno, ile) bez sprawdzania odległości; pula z atrybutów gracza
			if st.zajety then
				return { ok = false, powod = "zajety" }
			end
			st.zajety = true
			local ok, w = pcall(otworz, gracz, st, b, false, a)
			st.zajety = false
			return if ok then w else { ok = false, powod = tostring(w) }
		elseif polecenie == "daj_darmowa" then
			wygranaStraznika(gracz, { wynik = "wygrana", gatunek = a })
			return { ok = true, darmowe = st.dane.darmowe }
		elseif polecenie == "mod" then
			return { ok = true, mod = L.mod(D, st.dane), napis = st.modNapis }
		elseif polecenie == "ulepsz_ziarno" then -- (gracz, uid, { stat, cel, ziarno }) bez sprawdzania odległości (D-292)
			if st.zajety or type(b) ~= "table" then
				return { ok = false, powod = "zajety_albo_argumenty" }
			end
			st.zajety = true
			local ok, w = pcall(ulepsz, gracz, st, a, b.stat, b.cel, b.ziarno or 1)
			st.zajety = false
			return if ok then w else { ok = false, powod = tostring(w) }
		elseif polecenie == "dodaj_sztuke" then -- (gracz, { uid, id, kraina, oceny }) — sztuka do prób (D-292), bez Rybek
			if type(a) ~= "table" or D.przedmioty[a.id] == nil then
				return { ok = false, powod = "zle_argumenty" }
			end
			local dane = L.kopia(st.dane)
			table.insert(dane.egzemplarze, { uid = a.uid, id = a.id, kraina = a.kraina, oceny = a.oceny, plus = 0, kiedy = os.time() })
			dane.odkryte[a.id] = true
			return { ok = zapisz(gracz, st, L.czyste(D, dane)) }
		end
		return { ok = false, powod = "zla_akcja" }
	end
end
-- @/proby

kontener:SetAttribute("Stan", "dziala")
while true do
	pcall(podlaczWalki)
	for _, gracz in Players:GetPlayers() do
		if zaladuj(gracz) then
			pcall(publikujMod, gracz)
		end
	end
	task.wait(2)
end
