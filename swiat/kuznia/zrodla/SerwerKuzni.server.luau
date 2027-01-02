--[[
	SerwerKuzni — kuźnia: składniki z potworów i wykuwanie przedmiotów (D-214, etap 1; swiat/kuznia). Script,
	RunContext = Server, w kontenerze Workspace/Kuznia (budowa: swiat/kuznia/zbuduj.py). Poza Studio usuwa kontener.

	Właściciel stanu gracza to StanGracza (swiat/stan_gracza) — tu NIC nie jest trwałe poza jego profilem:
	  • składniki, egzemplarze, odkrycia, liczniki ochrony, zużyte tokeny = Sygnaly/DanePakietu (pakiet D.stan.pakiet);
	  • Rybki = Sygnaly/WydajZloto (źródło D.stan.zrodloWydatku, cel D.stan.celWykucia) PRZED losowaniem;
	  • tokeny krain: atrybut gracza TokenyKrainy_<kraina> (pisze StanGracza z łupu) + bilansTokenow z profilu kuźni
	    (wykucie −1) — kuźnia atrybutu nie zmienia, więc łup kowala (przyrost atrybutu) działa jak dawniej;
	  • wpływ na walkę = Sygnaly/Modyfikatory („ustaw”, gracz, D.stan.zrodloModyfikatorow): ZAŁOŻONY egzemplarz
	    zastępuje w swoim slocie przedmiot kowala (swiat/kowal_proba) — wpis = statystyki egzemplarza minus statystyki
	    przedmiotu kowala założonego w tym slocie (+ blok tarczy, gdy kowal odjął go za brak tarczy). Przedmioty kowala
	    czytamy jego modułami (tylko odczyt); dawne przedmioty graczy działają bez zmian.
	Składniki z łupu: Sygnaly/WynikWalki serwerów potworów krain (D.kontenery) — wygrana = składnik gatunku
	(zwykły 1 + drugi z szansą, rzadki 2, strażnik 3), przegrana nic. Kodu walk nie zmieniamy.

	ReplicatedStorage/Kuznia (RemoteFunction, tworzy ten skrypt; dziecko Scenka — RemoteEvent na scenki, etap 5):
		InvokeServer("stan")                       → widok (katalog, składniki z pozycją, granice, koszty, szanse = stałe
		                                              szanse z premią drzewka, unique %, gwarancja, poziom, egzemplarze,
		                                              tokeny, rybki …)
		InvokeServer("szanse", kraina | nil, wsad, slot?) → { ok, kraina, koszt, szanse, unique, gwarancja?, skladnik,
		                                              pozycja, razem, szansaWyzej, podglad? = { id, nazwa, ikona, poziom,
		                                              ile, szczebel, szczebli, nastepny?, nazwaNastepnego?, szansaWyzej } }
		                                              | odmowa — D-283 (Karol 15.12.2026): bez szczęścia; najlepszy składnik
		                                              wsadu wskazuje krainę (token i koszt) i przedmiot w puli, `podglad`
		                                              (gdy podany slot) = co wypada przy rzucie Common (okno: „LIKELY”);
		                                              slot zakładki WEAPONS → też `podglady` = { podglad + slot,
		                                              szansaSlotu } dla każdego slotu, który może wypaść (Karol 16.12)
		InvokeServer("wykuj", kraina, slot, wsad)  → { ok, przedmiot = { uid, id, nazwa, slot, kraina, rzadkosc,
		                                              statystyki, ikona … }, nowy, rybki, tokeny } | odmowa
		InvokeServer("zaloz", uid) / ("zdejmij", uid | slot) → { ok, zalozone, przedmiot? } | odmowa
		InvokeServer("ulepszenie", uid) → { ok, przedmiot, statystyki = { { id, ocena, wartosc, cele = { { ocena, szansa,
		                                   rolek, kosztMaks, potem, kroki, szanse } } } }, oceny, szanse, kosztRolki, rybki }
		InvokeServer("ulepsz", uid, statystyka, ocenaDocelowa) → { ok, sukces, przebieg = { { z, na, szansa, los,
		                                   trafiona } }, koszt, rybki, przedmiot } | odmowa (D-245: oceny F–SSS na kole;
		                                   pudło niczego nie zabiera poza Rybkami za odbyte rolki)
		InvokeServer("sprzedaj", uidy, potwierdzam?) → { ok, zloto, sprzedane = { uid }, odmowy = { [uid] = powod }, tekst?,
		                                   rybki? } — D-277 (Paweł 15.12.2026): sprzedaż wielu egzemplarzy naraz, w dowolnym
		                                   miejscu; cenę liczy serwer (L.cenaSprzedazy — to samo pole `cena` ma każdy egzemplarz
		                                   w widokach), ok = true, gdy poszła co najmniej jedna sztuka. Powody: nie_masz,
		                                   zalozony, potwierdz (Epic+, zaklęcie albo ocena S+ bez potwierdzam == true),
		                                   ostatnia_bron (po sprzedaży gracz nie miałby żadnej broni swojej klasy — kuźnia +
		                                   pakiet kowala), za_duzo (ponad D.sprzedaz.maksNaRaz uid albo kwotaMaks), zajety,
		                                   za_szybko, nieczynna, zle_argumenty, blad. Odmowa całego żądania ma ten sam kształt
		                                   (każdy uid z listy dostaje powód). Kolejność: zapis profilu bez egzemplarzy →
		                                   Rybki przez StanGracza/Sygnaly/Pety("przychod", źródło D.stan.zrodloPrzychodu) →
		                                   gdy przychód się nie uda, stara tabela wraca do profilu i odmowa „nieczynna”.
		odmowa = { ok = false, powod, tekst }. Klient wysyła tylko akcję, krainę, slot, wsad { [idSkładnika] = ile } albo
		uid — rzadkość, przedmiot i statystyki losuje serwer (Random serwera, logika LogikaKuzni). Limit 1 zapytanie na
		D.limity.odstepS s; „wykuj” tylko przy kowalu (≤ D.limity.odlegloscSt st od punktu E kuźni kowala).
	ReplicatedStorage/Enchanter (RemoteFunction, etap 2 — ten sam skrypt, ten sam profil i ta sama blokada „zajety”):
		InvokeServer("stan")          → { ok, rybki, przedmioty = { {uid, id, nazwa, slot, kraina, rzadkosc, zaklecie, koszt,
		                                 ikona, zalozony} } (tylko broń), zaklecia = { {id, nazwa, opis, …} },
		                                 szanse = {common, rare, epic, legendary}, szansaZadzialania, koszty }
		InvokeServer("zaklnij", uid)  → { ok, zaklecie = { id, nazwa, rzadkosc, opis, szansa, … }, poprzednie, rybki, koszt,
		                                 przedmiot } | odmowa; tylko przy magu (≤ D.limity.odlegloscSt st od punktu E
		                                 sklepu magicznego), Rybki (cel D.stan.celZaklecia) PRZED losowaniem, rzadkość
		                                 i zaklęcie losuje serwer; każdy dodatkowy argument = odmowa „zle_argumenty”.
	Scenki (ReplicatedStorage/Kuznia/Scenka, RemoteEvent): po udanym „wykuj” → { kto = UserId, nazwa, miejsce = "kuznia",
		rzadkosc, slot, czas }, po udanym „zaklnij” → { kto, nazwa, miejsce = "enchanter", rzadkosc, zaklecie, czas } —
		FireClient do graczy ≤ D.scenka.zasiegSt st od miejsca. Odgrywa je KlientScenekKuzni (ten kontener).
	Sygnaly/SterowanieSerwera (BindableFunction, haczyki testowe — tylko Studio): "zgodnosc" · "stan", gracz ·
		"daj_skladniki", gracz, wsad · "daj_tokeny", gracz, kraina, n · "wykuj_ziarno", gracz, ziarno, kraina, slot, wsad ·
		"lup", gracz, gatunek, wynik · "zaloz" / "zdejmij", gracz, uid · "mod", gracz ·
		"zaklnij_ziarno", gracz, ziarno, uid (bez sprawdzania odległości) · "enchanter", gracz (widok enchantera) ·
		"daj_przedmiot", gracz, id, rzadkosc, kraina, ziarno? (egzemplarz do prób sprzedaży, bez kosztów).
	D-280 (15.12.2026, agent Karola w porozumieniu z Pawłem — poradnik do wydania i więcej questów):
	• pierwsza broń: gracz bez broni w ręku (pusty slot Weapon — ani egzemplarz kuźni, ani przedmiot kowala) wykuwa
	  z zakładki WEAPONS zawsze broń (prośba o OffHand idzie w slot Weapon), a wykuta broń zakłada się sama
	  (odpowiedź „wykuj”: przedmiot.zalozony = true, zalozonoSamo = true);
	• Sygnaly/Poradnik (BindableFunction, tylko serwer, zostaje w wydaniu) — droga poradnika v2 (swiat/poradnik)
	  zamiast haczyków testowych: ("stan", gracz) → { ok, egzemplarzy, bronWReku, bronDoZaklecia, skladniki, tokeny }
	  · ("dar", gracz, { skladnik, ile, kraina }) → { ok, dodano, token } — składnik pierwszej krainy uzupełniony do
	  `ile` (najwyżej DAR_PORADNIKA_MAKS) i jeden token tej krainy, gdy go brak; tylko gracz z atrybutem PoradnikTrwa =
	  true (pisze go tylko serwer poradnika) i najwyżej raz na gracza w sesji serwera;
	  D-282 (15.12.2026, agent Karola w porozumieniu wg D-280 — poradnik obowiązkowy, ciche zabezpieczenie):
	  ("bron", gracz) → { ok, juz? | zalozono? | wykuto? } — krok kuźni, który długo się nie kończy, kończy serwer
	  poradnika, a gracz ma mieć broń klasy w ręku: broń już w ręku → nic (juz); wykuta broń w plecaku → zakłada ją;
	  inaczej wykucie broni pierwszej krainy z jego składników tej krainy (ta sama droga co okno: plan, wydatek — poradnik
	  trzyma bon na wykucie, zapis, OstatnieWykucie, samo założenie); tylko gracz z PoradnikTrwa = true;
	• questy (src/server/Questy.server.luau): ServerStorage.QuestPostep — "wykucia", "ocena_<ocena>" (udane ulepszenie),
	  "zaklecia", "sprzedaz" (sztuk).
	Karol 19.12 (zadanie: D-306 — STARTER PACK): Sygnaly/Sklep (BindableFunction, tylko serwer, zostaje w wydaniu) —
	  ("starter", gracz) → { ok, juz?, przedmiot? } | { ok = false, powod = "pelno" | "zajety" | "nieczynna" | … }: broń
	  Rare poziomu 1 klasy gracza, każda statystyka z oceną B, uid "STARTER" (najwyżej jedna na gracza); woła ją tylko
	  src/server/SklepRobux.
	  D-333 (24.12.2026, set za Robuxy): ("set", gracz, idSetu z Dane.Sety) → { ok = true, nowe, brak = 0 } | { ok = false,
	  powod = "pelno", nowe, brak } | { ok = false, powod = "zly_set" | "zajety" | "nieczynna" | … }: brakujące części
	  setu ze stałymi uid (raz na konto, ponowne wywołanie niczego nie dubluje); woła ją tylko src/server/SklepRobux.
]]
if not game:GetService("RunService"):IsStudio() then
	script.Parent:Destroy()
	return
end

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local kontener = script.Parent
local moduly = kontener:WaitForChild("Moduly")
local D = require(moduly:WaitForChild("DaneKuzni"))
local L = require(moduly:WaitForChild("LogikaKuzni"))
-- Karol 22.12 (zadanie: przedmioty Gór i nowe Unique): lista w dwóch modułach (limit 200 000 znaków na skrypt)
local PRZYPADKI = table.clone(require(moduly:WaitForChild("DaneKuzniPrzypadki")))
for _, przypadek in require(moduly:WaitForChild("DaneKuzniPrzypadki2")) do
	table.insert(PRZYPADKI, przypadek)
end
local sterowanie = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieSerwera")
local S = D.stan
local K = D.kowal
local T = D.teksty
local P = D.prefiks
local los = Random.new()

local okL, nL, zleL = L.sprawdzPrzypadki(D, PRZYPADKI)
kontener:SetAttribute("ZgodnoscLogiki", if okL then string.format("ok %d", nL) else "BŁĄD: " .. table.concat(zleL, ", "))
if not okL then
	warn(P .. "logika ≠ przypadki wzorcowe: " .. table.concat(zleL, ", "))
end

------------------------------------------------------------------ zdalna funkcja w ReplicatedStorage
local rf = RS:FindFirstChild(D.zdalne.kuznia)
if rf ~= nil and (not rf:IsA("RemoteFunction") or rf:GetAttribute("Wygenerowane") ~= true) then
	warn(P .. "ReplicatedStorage/" .. D.zdalne.kuznia .. " istnieje i nie jest nasze — nie ruszam, kuźnia nieczynna")
	kontener:SetAttribute("Stan", "konflikt nazwy w ReplicatedStorage")
	return
end
local rfE = RS:FindFirstChild(D.zdalne.enchanter)
if rfE ~= nil and (not rfE:IsA("RemoteFunction") or rfE:GetAttribute("Wygenerowane") ~= true) then
	warn(P .. "ReplicatedStorage/" .. D.zdalne.enchanter .. " istnieje i nie jest nasze — nie ruszam, kuźnia nieczynna")
	kontener:SetAttribute("Stan", "konflikt nazwy w ReplicatedStorage")
	return
end
if rf == nil then
	rf = Instance.new("RemoteFunction")
	rf.Name = D.zdalne.kuznia
	rf:SetAttribute("Wygenerowane", true)
	rf:SetAttribute("Zrodlo", "swiat/kuznia")
	rf.Parent = RS
end
local scenkaEv = rf:FindFirstChild(D.zdalne.scenka)
if scenkaEv == nil or not scenkaEv:IsA("RemoteEvent") then
	scenkaEv = Instance.new("RemoteEvent")
	scenkaEv.Name = D.zdalne.scenka
	scenkaEv.Parent = rf
end
if rfE == nil then
	rfE = Instance.new("RemoteFunction")
	rfE.Name = D.zdalne.enchanter
	rfE:SetAttribute("Wygenerowane", true)
	rfE:SetAttribute("Zrodlo", "swiat/kuznia")
	rfE.Parent = RS
end

local stany = {}   -- [gracz] = { dane, zajety, kolejka, modNapis }
local ostatnie = {}
local ostatnieE = {}
local liczniki = { LicznikWykuc = 0, LicznikSkladnikow = 0, LicznikOdmow = 0, LicznikZalozen = 0, LicznikZaklec = 0,
	LicznikScenek = 0, LicznikUlepszen = 0, LicznikPudel = 0, LicznikRolek = 0, LicznikSprzedazy = 0,
	SprzedanychPrzedmiotow = 0 }

local function dolicz(nazwa, ile)
	liczniki[nazwa] = (liczniki[nazwa] or 0) + (ile or 1) -- licznik spoza listy nie może wywrócić płatnej akcji
	kontener:SetAttribute(nazwa, liczniki[nazwa])
end

------------------------------------------------------------------ styk ze stanem gracza (FindFirstChild + pcall)
local function sygnalStanu(nazwa)
	local k = workspace:FindFirstChild(S.kontener)
	-- dopóki serwer stanu nie wstał, jego BindableFunction nie ma OnInvoke — Invoke czekałby bez końca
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
	-- zapis postępu (D-110): do wczytania profilu DanePakietu odmawia, a "czytaj" daje nil — czekamy
	if gracz:GetAttribute(S.atrybutWczytania) == false or gracz.Parent ~= Players then
		return nil
	end
	local ok, v = wolaj(sygnalStanu(S.danePakietu), "czytaj", gracz, S.pakiet)
	if not ok then
		return nil
	end
	-- 6.12.2026: dawne id w zapisie → zamienniki z puli (L.czyste); wpis w konsoli serwera, jak u kowala
	if type(v) == "table" and type(v.egzemplarze) == "table" and type(D.zamienniki) == "table" then
		for _, e in v.egzemplarze do
			local stare = type(e) == "table" and e.id
			if type(stare) == "string" and D.przedmioty[stare] == nil and D.zamienniki[stare] ~= nil then
				print(P .. gracz.Name .. ": dawny przedmiot " .. stare .. " -> " .. tostring(D.zamienniki[stare]))
			end
		end
	end
	st = { dane = L.czyste(D, v), zajety = false, kolejka = {}, modNapis = nil }
	stany[gracz] = st
	return st
end

local function zapisz(gracz, st, dane)
	local ok, w = wolaj(sygnalStanu(S.danePakietu), "zapisz", gracz, S.pakiet, dane)
	if ok and type(w) == "table" and w.ok == true then
		st.dane = dane
		return true
	end
	warn(P .. "zapis danych kuźni odrzucony: " .. tostring(type(w) == "table" and w.powod or w))
	return false
end

local function klasaGracza(gracz)
	local c = gracz:GetAttribute(S.atrybutKlasy)
	if type(c) == "string" and D.klasyGracza[c] ~= nil then
		return D.klasyGracza[c]
	end
	return D.klasaDomyslna
end

local function liczbaAtrybutu(gracz, nazwa, domyslna)
	local v = gracz:GetAttribute(nazwa)
	return if type(v) == "number" and v == v then math.floor(v) else domyslna
end

-- D-283 (Karol 15.12.2026): punkt zaczepienia drzewka gracza — atrybuty <D.szanse.drzewko.atrybut><rzadkość>
-- (np. DrzewkoKuzni_legendary = 1.5 → +1,5 punktu procentowego). Od D-323 (Paweł 22.12.2026) Legendary pisze heks LUCKY FORGE.
local function premiaDrzewka(gracz)
	local A = D.szanse.drzewko.atrybut
	local w, jest = {}, false
	for i = 2, #D.rzadkosci.kolejnosc do
		local r = D.rzadkosci.kolejnosc[i]
		local v = gracz:GetAttribute(A .. r)
		if type(v) == "number" and v == v and v > 0 then
			w[r] = v
			jest = true
		end
	end
	return if jest then w else nil
end

local function tokeny(gracz, st)
	local a = {}
	for _, k in D.kolejnoscKrain do
		a[k] = gracz:GetAttribute(S.atrybutTokenow .. k)
	end
	return L.tokenyDostepne(D, a, st.dane)
end

------------------------------------------------------------------ przedmioty kowala (tylko odczyt jego modułów)
local kowalModuly = nil

local function kowal()
	local k = workspace:FindFirstChild(K.kontener)
	if not k then
		return nil
	end
	if kowalModuly and kowalModuly.kont == k then
		return kowalModuly
	end
	local m = k:FindFirstChild(K.moduly)
	local md = m and m:FindFirstChild(K.daneModul)
	local ml = m and m:FindFirstChild(K.logikaModul)
	if not md or not ml or not md:IsA("ModuleScript") or not ml:IsA("ModuleScript") then
		return nil
	end
	local ok, DK, LKw = pcall(function()
		return require(md), require(ml)
	end)
	if not ok or type(DK) ~= "table" or type(LKw) ~= "table" or type(DK.przedmioty) ~= "table" then
		return nil
	end
	kowalModuly = { DK = DK, LK = LKw, kont = k }
	return kowalModuly
end

-- statystyki przedmiotów kowala założonych w slotach, czy kowal odjął blok tarczy, blok tarczy ze wzoru
local function kowalSloty(gracz, klasa)
	local kw = kowal()
	if not kw or type(kw.DK.klasy) ~= "table" or kw.DK.klasy[klasa] == nil then
		return {}, false, 0
	end
	local DK, LKw = kw.DK, kw.LK
	local ok, v = wolaj(sygnalStanu(S.danePakietu), "czytaj", gracz, K.pakiet)
	if not ok then
		return {}, false, 0
	end
	local dane = LKw.czyste(DK, v)
	local napis = nil
	local pk = workspace:FindFirstChild(K.przymierzalnia)
	local ps = pk and pk:FindFirstChild("Sygnaly")
	local pf = ps and ps:FindFirstChild(K.sterowaniePrzymierzalni)
	if pf and pf:IsA("BindableFunction") then
		local a = gracz:GetAttribute(K.atrybutStroju .. klasa)
		napis = if type(a) == "string" then a else nil
	end
	local tarcza = DK.klasy[klasa].tarcza == true
	local sloty, maTarcze, ids = {}, false, {}
	for _, id in LKw.zalozone(DK, klasa, dane, napis) do
		local Pk = DK.przedmioty[id]
		local st = LKw.statystyki(DK, id, dane.przedmioty[id].poziom)
		if not tarcza then
			st.tarcza = nil
		end
		sloty[Pk.slot] = st
		ids[Pk.slot] = id
		if Pk.slot == "OffHand" then
			maTarcze = true
		end
	end
	return sloty, tarcza and not maTarcze, if type(DK.blokTarczy) == "number" then DK.blokTarczy else 0, ids
end

------------------------------------------------------------------ premie setów i wygląd wykutej zbroi (Paweł 5.12.2026)
-- Komplet 5 części zbroi jednego setu (Shared.PremieSetow, propozycja) = procent statystyk: osobne źródło Modyfikatorów
-- „sety” (pole procent, jak pet). Części liczymy ze slotów: egzemplarz kuźni zastępuje przedmiot kowala w swoim slocie.
-- Atrybut gracza StrojKuzni_<klasa> = „id,id,…” przedmiotów bazowych założonych egzemplarzy, które mają model na kocie
-- (zbroje gładkie — Q166 b: tylko z kuźni; od 6.12 także broń i tarcza); ubiera je KotRasySwiatClient razem ze strojem
-- z przymierzalni, a w walce Ubieranie.strojWidoczny.
local PremieSetow = nil
local function premieSetow()
	if PremieSetow == nil then
		local sh = RS:FindFirstChild("Shared")
		local m = sh and sh:FindFirstChild("PremieSetow")
		local ok, v = pcall(function()
			return require(m)
		end)
		PremieSetow = if ok and type(v) == "table" then v else false
	end
	return PremieSetow or nil
end
local ZRODLO_SETOW = "sety"

local function publikujSety(gracz, st, klasa, idsKowala)
	local PS = premieSetow()
	if not PS then
		return
	end
	local wSlotach = table.clone(idsKowala or {})
	local stroj = {}
	for slot, uid in st.dane.zalozone do
		local e = L.egzemplarz(st.dane, uid)
		if e then
			wSlotach[slot] = e.id
			-- Paweł 6.12 („nie widzę tarczy, którą wykułem, na kocie”): założona wykuta broń i tarcza też idą do
			-- atrybutu wyglądu — kot w świecie i w walce bierze je przed przedmiotem od kowala z tego samego slotu
			local Pe = D.przedmioty[e.id]
			if PS.czesc[e.id] or (Pe and Pe.klasa == klasa and (slot == "Weapon" or slot == "OffHand")) then
				table.insert(stroj, e.id)
			end
		end
	end
	table.sort(stroj)
	local napisStroju = table.concat(stroj, ",")
	if gracz:GetAttribute("StrojKuzni_" .. klasa) ~= napisStroju then
		gracz:SetAttribute("StrojKuzni_" .. klasa, napisStroju)
	end
	local lista = {}
	for _, id in wSlotach do
		table.insert(lista, id)
	end
	local procent, pelne = PS.premieKompletow(lista)
	local napis = table.concat(pelne, ",")
	if napis == st.setyNapis then
		return
	end
	local f = sygnalStanu(S.modyfikatory)
	if not f then
		return
	end
	local ok, w
	if napis == "" then
		ok, w = wolaj(f, "usun", gracz, ZRODLO_SETOW)
	else
		ok, w = wolaj(f, "ustaw", gracz, ZRODLO_SETOW, { procent = procent })
	end
	if ok and type(w) == "table" and w.ok == true then
		st.setyNapis = napis
		gracz:SetAttribute("PelneSety", napis)
		kontener:SetAttribute("OstatnieSety", gracz.Name .. ":" .. napis)
	else
		warn(P .. "Modyfikatory odrzuciły premie setów: " .. tostring(type(w) == "table" and w.powod or w))
	end
end

local function napisModu(m)
	local cz = {}
	for _, s in D.statystyki do
		local v = if s == "bron" or s == "pancerz" or s == "tarcza" then m[s] else (m.statystyki and m.statystyki[s])
		if v ~= nil then
			table.insert(cz, s .. "=" .. tostring(v))
		end
	end
	if m.zaklecie ~= nil then
		table.insert(cz, "zaklecie=" .. tostring(m.zaklecie))
	end
	return table.concat(cz, ",")
end

local function publikujMod(gracz)
	local st = stany[gracz]
	if not st then
		return
	end
	local klasa = klasaGracza(gracz)
	local m = {}
	local sloty, bez, blok, idsKowala = kowalSloty(gracz, klasa)
	if next(st.dane.zalozone) ~= nil then
		m = L.mod(D, st.dane, klasa, sloty, bez, blok)
	end
	local okS, bladS = pcall(publikujSety, gracz, st, klasa, idsKowala)
	if not okS then
		warn(P .. "premie setów: " .. tostring(bladS))
	end
	local napis = napisModu(m)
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
	end
	if ok and type(w) == "table" and w.ok == true then
		st.modNapis = napis
		kontener:SetAttribute("OstatnieModyfikatory", gracz.Name .. ":" .. napis)
	else
		warn(P .. "Modyfikatory odrzuciły wpis kuźni: " .. tostring(type(w) == "table" and w.powod or w))
	end
end

------------------------------------------------------------------ widoki dla okna
local ikonyCache = nil

local function ikona(id)
	if ikonyCache == nil then
		ikonyCache = { items = {}, ikony = {} }
		local sh = RS:FindFirstChild("Shared")
		for pole, nazwa in { items = "Items", ikony = "IkonyPrzedmiotow" } do
			local m = sh and sh:FindFirstChild(nazwa)
			if m and m:IsA("ModuleScript") then
				local ok, v = pcall(require, m)
				if ok and type(v) == "table" then
					ikonyCache[pole] = v
				end
			end
		end
	end
	local it = ikonyCache.items[id]
	if type(it) == "table" and type(it.icon) == "string" and it.icon ~= "" then
		return it.icon
	end
	local ik = ikonyCache.ikony[id]
	return if type(ik) == "string" then ik else ""
end

local zakleciaPoId = {}
for _, z in D.enchanter.zaklecia do
	zakleciaPoId[z.id] = z
end

-- zaklęcie egzemplarza { id, rzadkosc } → widok dla okna: + nazwa, opis, szansa (według rzadkości — projekt),
-- szansaWalki (stała szansa silnika walki, z którą zaklęcie dziś działa), efekt
local function widokZaklecia(z)
	if type(z) ~= "table" then
		return nil
	end
	local Z = zakleciaPoId[z.id]
	return { id = z.id, rzadkosc = z.rzadkosc, nazwa = if Z then Z.nazwa else z.id, opis = if Z then Z.opis else "",
		szansa = L.szansaZaklecia(D, z.rzadkosc), szansaWalki = if Z then Z.szansaWalki else 0,
		efekt = if Z then Z.efekt else nil }
end

-- D-269: mnożnik całego ciosu broni z oceny obrażeń (karta pokazuje ten sam przedział co walka)
local function mnoznikCiosu(e)
	local Pd = D.przedmioty[e.id]
	local MC = D.oceny.mnoznikCiosu
	if Pd == nil or Pd.slot ~= "Weapon" or MC == nil or e.statystyki.bron == nil then
		return nil
	end
	return MC[L.ocenaStatystyki(D, e, "bron")]
end

local function widokEgzemplarza(st, e)
	local Pd = D.przedmioty[e.id]
	return { uid = e.uid, id = e.id, nazwa = Pd.nazwa, slot = Pd.slot, kraina = e.kraina, rzadkosc = e.rzadkosc,
		statystyki = L.kopia(e.statystyki), zaklecie = widokZaklecia(e.zaklecie), ikona = ikona(e.id), poziom = Pd.poziom,
		kiedy = e.kiedy, zalozony = st.dane.zalozone[Pd.slot] == e.uid, ulepszen = e.ulepszen or 0, mnoznik = e.mnoznik or 1,
		oceny = L.ocenyEgzemplarza(D, e), rozrzut = e.rozrzut, mnoznikCiosu = mnoznikCiosu(e),
		-- D-277: cena sprzedaży w Rybkach (liczy serwer; klient tylko sumuje do podglądu) i czy sprzedaż wymaga
		-- potwierdzenia (bez potwierdzam == true serwer odmówi powodem „potwierdz”)
		cena = L.cenaSprzedazy(D, e), potwierdz = L.potwierdzSprzedaz(D, e) }
end

local function widokEnchantera(gracz, st)
	local przedmioty = {}
	for _, e in st.dane.egzemplarze do
		local ok, pl = L.planZaklecia(D, st.dane, e.uid)
		if ok then
			local w = widokEgzemplarza(st, e)
			w.koszt = pl.koszt
			table.insert(przedmioty, w)
		end
	end
	local zaklecia = {}
	for _, z in D.enchanter.zaklecia do
		table.insert(zaklecia, { id = z.id, nazwa = z.nazwa, opis = z.opis, efekt = z.efekt, szansaWalki = z.szansaWalki })
	end
	return { ok = true, rybki = liczbaAtrybutu(gracz, S.atrybutZlota, 0), przedmioty = przedmioty, zaklecia = zaklecia,
		szanse = L.kopia(D.enchanter.szanse), szansaZadzialania = L.kopia(D.enchanter.szansaZadzialania),
		koszty = L.kopia(D.koszty.zaklecie), sloty = L.kopia(D.enchanter.sloty) }
end

local function okragle(sz)
	local w = {}
	for k, v in sz do
		w[k] = math.floor(v * 100 + 0.5) / 100
	end
	return w
end

local function widok(gracz, st)
	local klasa = klasaGracza(gracz)
	local katalog = {}
	for _, id in D.katalog[klasa] or {} do
		local Pd = D.przedmioty[id]
		-- stopien (zwykly / rzadki / epicki / legendary / unique; rzadki od D-285): ramka kafla w katalogu okna, także niezdobytego (Paweł 15.12)
		table.insert(katalog, { id = id, nazwa = Pd.nazwa, slot = Pd.slot, kraina = Pd.kraina, poziom = Pd.poziom, stopien = Pd.stopien,
			odkryty = st.dane.odkryte[id] == true, ikona = ikona(id) })
	end
	local skladniki = {}
	for _, Sk in D.skladniki do
		local n = st.dane.skladniki[Sk.id]
		if n then
			table.insert(skladniki, { id = Sk.id, nazwa = Sk.nazwa, ile = n, pozycja = Sk.pozycja, kraina = Sk.kraina,
				ranga = Sk.ranga, cena = L.cenaSkladnika(D, Sk.id) }) -- cena sztuki przy sprzedaży (Karol 16.12, D-292)
		end
	end
	local szanse = L.szanseZGwarancja(D, L.szanseStale(D, premiaDrzewka(gracz)), L.gwarancja(D, st.dane))
	local egzemplarze = {}
	for _, e in st.dane.egzemplarze do
		table.insert(egzemplarze, widokEgzemplarza(st, e))
	end
	local krainy = {}
	for k, v in D.krainy do
		krainy[k] = v.nr
	end
	-- D-333: części setów za Robuxy, które gracz dostał (nie ma ich w `katalog`, bo nie da się ich wykuć) — okno Index
	-- pokazuje set także po sprzedaniu części
	local odkryteSklepu = {}
	for _, Zs in D.setySklepu do
		if Zs.klasa == klasa then
			for _, C in Zs.przedmioty do
				if st.dane.odkryte[C.id] == true then
					table.insert(odkryteSklepu, C.id)
				end
			end
		end
	end
	-- Paweł 23.12.2026: okno pokazuje litość z D-309 jako pasek { ile = wykucia bez Legendary, prog = które wykucie jest
	-- pewne }. Pewne = punkty litości zabrały wszystko niższym rzadkościom (zostaje Legendary i Unique, oba zerują licznik).
	local litosc = nil
	local Li = D.ochrona.litosc
	if Li and Li.naWykucie > 0 then
		local baza, nizsze = L.szanseStale(D, premiaDrzewka(gracz)), 0
		for _, r in Li.zabiera do
			nizsze += baza[r] or 0
		end
		litosc = { ile = st.dane.bezLegendy or 0, prog = Li.od + math.ceil(nizsze / Li.naWykucie - 1e-6) }
	end
	local G = D.granice
	return {
		ok = true, litosc = litosc, klasa = gracz:GetAttribute(S.atrybutKlasy), klasaKatalogu = klasa,
		rybki = liczbaAtrybutu(gracz, S.atrybutZlota, 0), tokeny = tokeny(gracz, st),
		katalog = katalog, odkryteSklepu = odkryteSklepu, skladniki = skladniki,
		granice = { min = G.min, max = G.max, sloty = G.sloty, stos = G.stos },
		koszty = L.kopia(D.koszty.wykucie), szanse = okragle(szanse), unique = okragle(szanse).unique,
		gwarancja = L.gwarancja(D, st.dane), pozycji = D.pozycji, wyzej = L.kopia(D.drabina.wyzej),
		poziom = liczbaAtrybutu(gracz, S.atrybutPoziomu, 1), krainy = krainy,
		egzemplarze = egzemplarze, zalozone = L.kopia(st.dane.zalozone),
		sprzedaz = { maksNaRaz = D.sprzedaz.maksNaRaz, potwierdzOd = D.sprzedaz.potwierdzOd,
			potwierdzOcenaOd = D.sprzedaz.potwierdzOcenaOd },
	}
end

local function odmowa(powod, dodatki)
	dolicz("LicznikOdmow")
	local w = { ok = false, powod = powod, tekst = T[powod] or T.blad }
	if dodatki then
		for k, v in dodatki do
			w[k] = v
		end
	end
	return w
end

------------------------------------------------------------------ czynności
local function zwolnij(gracz, st)
	st.zajety = false
	if #st.kolejka > 0 then
		local d = st.dane
		for _, w in st.kolejka do
			d = L.dodajSkladniki(D, d, w)
		end
		st.kolejka = {}
		zapisz(gracz, st, d)
	end
end

-- punkt E kuźni kowala (część w Workspace/KowalProba/Kuznia) i punkt E sklepu magicznego (mapa bazaru; zapas z danych)
local function punktKowala()
	local k = workspace:FindFirstChild(K.kontener)
	local m = k and k:FindFirstChild(K.model)
	local e = m and m:FindFirstChild(K.punktE, true)
	return if e and e:IsA("BasePart") then e.Position else nil
end

local function punktMaga()
	local M = D.enchanter.mag
	local k = workspace:FindFirstChild(M.kontener)
	local g = k and k:FindFirstChild(M.grupa)
	local i = g and g:FindFirstChild("_Interakcja")
	local c = i and i:FindFirstChild(M.czesc)
	if c and c:IsA("BasePart") then
		return c.Position
	end
	return Vector3.new(M.zapas[1], M.zapas[2], M.zapas[3])
end

local function blisko(gracz, punkt)
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not hrp or not hrp:IsA("BasePart") or not punkt then
		return false
	end
	return (hrp.Position - punkt).Magnitude <= D.limity.odlegloscSt
end

-- scenka w świecie: tylko do graczy w pobliżu miejsca (bez FireAllClients); błąd scenki nie psuje wyniku czynności
local function scenka(gracz, info, punkt)
	if not punkt then
		return
	end
	info.kto = gracz.UserId
	info.nazwa = gracz.DisplayName
	info.czas = D.scenka.czasS
	local n = 0
	for _, p in Players:GetPlayers() do
		local postac = p.Character
		local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
		if hrp and hrp:IsA("BasePart") and (hrp.Position - punkt).Magnitude <= D.scenka.zasiegSt then
			scenkaEv:FireClient(p, info)
			n += 1
		end
	end
	dolicz("LicznikScenek")
	kontener:SetAttribute("OstatniaScenka", string.format("%s:%s:%s:%d", info.miejsce, tostring(info.rzadkosc),
		tostring(info.slot or info.zaklecie), n))
end

-- D-280 (15.12.2026, agent Karola w porozumieniu z Pawłem): postęp questów (src/server/Questy.server.luau) — jedno
-- zdarzenie serwera, bez czekania na odbiorcę
local function questPostep(gracz, licznik, ile)
	local q = game:GetService("ServerStorage"):FindFirstChild("QuestPostep")
	if q and q:IsA("BindableEvent") then
		q:Fire(gracz, licznik, ile or 1)
	end
end

-- D-280 (15.12.2026, agent Karola w porozumieniu z Pawłem; Zadania: „pierwsze wykucie bez broni w ręku najpierw
-- w slot broni… i pierwsza wykuta broń zakłada się sama”): pusty slot broni = ani egzemplarz kuźni, ani przedmiot
-- kowala; błąd odczytu kowala = „ma broń” (bez zmiany zachowania)
local SLOT_BRONI = "Weapon"
local function bezBroniWReku(gracz, st)
	if st.dane.zalozone[SLOT_BRONI] ~= nil then
		return false
	end
	local okK, sloty = pcall(kowalSloty, gracz, klasaGracza(gracz))
	return okK and type(sloty) == "table" and sloty[SLOT_BRONI] == nil
end

local function zalozSamo(gracz, st, uid)
	local ok, w = L.zaloz(D, st.dane, klasaGracza(gracz), liczbaAtrybutu(gracz, S.atrybutPoziomu, 1), uid)
	if not ok or not zapisz(gracz, st, w) then
		return false
	end
	dolicz("LicznikZalozen")
	dolicz("LicznikPierwszychBroni")
	local okM, bladM = pcall(publikujMod, gracz)
	if not okM then
		warn(P .. "modyfikatory pierwszej broni: " .. tostring(bladM))
	end
	return true
end

-- wykucie: plan (wejście, posiadanie, token, pula) → Rybki PRZED losowaniem → losowanie i zapis egzemplarza
local function wykuj(gracz, st, kraina, slot, wsad, ziarno)
	local klasa = klasaGracza(gracz)
	-- D-280: bez broni w ręku zakładka WEAPONS daje broń (okno losuje Weapon albo OffHand — u Wojownika co drugie
	-- pierwsze wykucie było tarczą, a gracz bez poradnika bił gołymi łapami)
	local pierwszaBron = bezBroniWReku(gracz, st)
	if pierwszaBron and slot ~= SLOT_BRONI and table.find(D.zakladki.WEAPONS, slot) then
		slot = SLOT_BRONI
	end
	local ok, pl = L.plan(D, st.dane, klasa, kraina, slot, wsad, tokeny(gracz, st),
		liczbaAtrybutu(gracz, S.atrybutPoziomu, 1), premiaDrzewka(gracz))
	if not ok then
		return odmowa(pl)
	end
	local okW, w = wolaj(sygnalStanu(S.wydaj), gracz, { ile = pl.koszt, zrodlo = S.zrodloWydatku, cel = S.celWykucia })
	if not okW or type(w) ~= "table" then
		return odmowa("nieczynna")
	end
	if w.ok ~= true then
		if w.powod == "za_malo" then
			local brak = if type(w.brakuje) == "number" then w.brakuje else pl.koszt
			return odmowa("za_malo_rybek", { brakuje = brak, koszt = pl.koszt, tekst = string.format(T.za_malo_rybek, brak) })
		end
		return odmowa("blad", { powodStanu = w.powod })
	end
	local r = if ziarno ~= nil then Random.new(ziarno) else los
	local losy = {}
	for i = 1, 6 + 2 * #D.statystyki do -- + losy statystyk dodatkowych i rozrzutu broni (D-269) i skoku szczebla (D-283)
		losy[i] = r:NextNumber()
	end
	local nowe, e, nowy = L.wykonaj(D, st.dane, pl, wsad, losy, os.time())
	if not zapisz(gracz, st, nowe) then
		warn(P .. string.format("%s zapłacił %d, ale zapis egzemplarza się nie udał", gracz.Name, pl.koszt))
		return odmowa("blad")
	end
	dolicz("LicznikWykuc")
	-- D-280: pierwsza wykuta broń zakłada się sama (przed atrybutem OstatnieWykucie — poradnik czyta po nim stan broni)
	local samo = false
	if pierwszaBron and D.przedmioty[e.id].slot == SLOT_BRONI then
		samo = zalozSamo(gracz, st, e.uid)
	end
	questPostep(gracz, "wykucia", 1) -- D-280: questy
	kontener:SetAttribute("OstatnieWykucie", string.format("%s:%s:%s:%s:P%s", gracz.Name, e.id, e.rzadkosc, e.kraina,
		tostring(pl.pozycja)))
	local okS, bladS = pcall(scenka, gracz, { miejsce = "kuznia", rzadkosc = e.rzadkosc, slot = D.przedmioty[e.id].slot },
		punktKowala())
	if not okS then
		warn(P .. "scenka kuźni: " .. tostring(bladS))
	end
	return { ok = true, przedmiot = widokEgzemplarza(st, e), nowy = nowy, rybki = w.zloto, tokeny = tokeny(gracz, st),
		koszt = pl.koszt, pozycja = pl.pozycja, szansaWyzej = pl.szansaWyzej, gwarancja = pl.gwarancja, zalozonoSamo = samo }
end

local function zaloz(gracz, st, uid)
	local ok, w = L.zaloz(D, st.dane, klasaGracza(gracz), liczbaAtrybutu(gracz, S.atrybutPoziomu, 1), uid)
	if not ok then
		return odmowa(w)
	end
	if not zapisz(gracz, st, w) then
		return odmowa("blad")
	end
	dolicz("LicznikZalozen")
	publikujMod(gracz)
	return { ok = true, zalozone = L.kopia(st.dane.zalozone), przedmiot = widokEgzemplarza(st, L.egzemplarz(st.dane, uid)) }
end

local function zdejmij(gracz, st, cel)
	local ok, w = L.zdejmij(D, st.dane, cel)
	if not ok then
		return odmowa(w)
	end
	if not zapisz(gracz, st, w) then
		return odmowa("blad")
	end
	publikujMod(gracz)
	return { ok = true, zalozone = L.kopia(st.dane.zalozone) }
end

-- zaklęcie: plan (egzemplarz gracza, tylko broń) → Rybki PRZED losowaniem → rzadkość i zaklęcie z Random serwera →
-- zapis (nowe zastępuje poprzednie) → wpis Modyfikatory (gdy broń założona) → scenka u maga
local function zaklnij(gracz, st, uid, ziarno)
	local ok, pl = L.planZaklecia(D, st.dane, uid)
	if not ok then
		return odmowa(pl)
	end
	local okW, w = wolaj(sygnalStanu(S.wydaj), gracz, { ile = pl.koszt, zrodlo = S.zrodloWydatku, cel = S.celZaklecia })
	if not okW or type(w) ~= "table" then
		return odmowa("nieczynna")
	end
	if w.ok ~= true then
		if w.powod == "za_malo" then
			local brak = if type(w.brakuje) == "number" then w.brakuje else pl.koszt
			return odmowa("za_malo_rybek", { brakuje = brak, koszt = pl.koszt, tekst = string.format(T.za_malo_rybek, brak) })
		end
		return odmowa("blad", { powodStanu = w.powod })
	end
	local r = if ziarno ~= nil then Random.new(ziarno) else los
	local nowe, z, poprzednie = L.zaklnij(D, st.dane, uid, { r:NextNumber(), r:NextNumber() })
	if z == nil or not zapisz(gracz, st, nowe) then
		warn(P .. string.format("%s zapłacił %d, ale zapis zaklęcia się nie udał", gracz.Name, pl.koszt))
		return odmowa("blad")
	end
	dolicz("LicznikZaklec")
	questPostep(gracz, "zaklecia", 1) -- D-280: questy
	kontener:SetAttribute("OstatnieZaklecie", string.format("%s:%s:%s:%s", gracz.Name, uid, z.id, z.rzadkosc))
	publikujMod(gracz)
	local okS, bladS = pcall(scenka, gracz, { miejsce = "enchanter", rzadkosc = z.rzadkosc, zaklecie = z.id }, punktMaga())
	if not okS then
		warn(P .. "scenka maga: " .. tostring(bladS))
	end
	return { ok = true, zaklecie = widokZaklecia(z), poprzednie = widokZaklecia(poprzednie), rybki = w.zloto,
		koszt = pl.koszt, przedmiot = widokEgzemplarza(st, L.egzemplarz(st.dane, uid)) }
end

-- ulepszanie ocen statystyk na kole (D-245, Paweł 7.12.2026): gracz wybiera statystykę i ocenę docelową; koło losuje
-- od oceny startowej po jednym stopniu, każda rolka kosztuje Rybki, pierwsze pudło kończy próbę bez zmian w przedmiocie.
-- Kolejność: plan → gracz ma Rybki na wszystkie rolki → przebieg z Random serwera (jeszcze nikomu nie pokazany) →
-- Rybki za rolki, które się odbyły → zapis → Modyfikatory, gdy egzemplarz był założony. Nieudana płatność = odmowa
-- i przebieg przepada.
-- Cena rolki zależy od rzadkości (Karol 1.01.2027); w poradniku zostaje sama cena krainy, bo gracz ma Rybki odliczone
-- na próby, a pierwsze wykucie bywa Epic albo lepsze
local function cenaPodstawowa(gracz)
	return gracz:GetAttribute("PoradnikTrwa") == true
end

local function planyUlepszenia(st, e, podstawowa)
	local wynik = {}
	for _, s in D.statystyki do
		if e.statystyki[s] ~= nil then
			local obecna = L.ocenaStatystyki(D, e, s)
			local cele = {}
			for _, o in D.oceny.kolejnosc do
				local ok, pl = L.planUlepszenia(D, st.dane, e.uid, s, o, podstawowa)
				if ok then
					table.insert(cele, { ocena = o, szansa = pl.szansa, rolek = #pl.kroki, kosztMaks = pl.kosztMaks,
						potem = pl.potem, kroki = pl.kroki, szanse = pl.szanse })
				end
			end
			table.insert(wynik, { id = s, ocena = obecna, wartosc = e.statystyki[s], cele = cele })
		end
	end
	return wynik
end

local nrUlepszenia = 0
local function ulepsz(gracz, st, uid, stat, cel, ziarno)
	local ok, pl = L.planUlepszenia(D, st.dane, uid, stat, cel, cenaPodstawowa(gracz))
	if not ok then
		return odmowa(pl)
	end
	local byl = L.egzemplarz(st.dane, uid)
	local zalozony = byl ~= nil and st.dane.zalozone[D.przedmioty[byl.id].slot] == uid
	local ma = liczbaAtrybutu(gracz, S.atrybutZlota, 0)
	if ma < pl.kosztMaks then
		local brak = pl.kosztMaks - ma
		return odmowa("za_malo_rybek", { brakuje = brak, koszt = pl.kosztMaks, tekst = string.format(T.za_malo_rybek, brak) })
	end
	local r = if ziarno ~= nil then Random.new(ziarno) else los
	local losy = {}
	for i = 1, #pl.kroki do
		losy[i] = r:NextNumber()
	end
	local nowe, sukces, przebieg = L.ulepsz(D, st.dane, pl, losy)
	local koszt = pl.kosztRolki * #przebieg
	local okW, w = wolaj(sygnalStanu(S.wydaj), gracz, { ile = koszt, zrodlo = S.zrodloWydatku, cel = D.oceny.celWydatku })
	if not okW or type(w) ~= "table" then
		return odmowa("nieczynna")
	end
	if w.ok ~= true then
		if w.powod == "za_malo" then
			local brak = if type(w.brakuje) == "number" then w.brakuje else koszt
			return odmowa("za_malo_rybek", { brakuje = brak, koszt = pl.kosztMaks, tekst = string.format(T.za_malo_rybek, brak) })
		end
		return odmowa("blad", { powodStanu = w.powod })
	end
	if sukces and not zapisz(gracz, st, nowe) then
		warn(P .. string.format("%s zapłacił %d, ale zapis ulepszenia się nie udał", gracz.Name, koszt))
		return odmowa("blad")
	end
	dolicz(if sukces then "LicznikUlepszen" else "LicznikPudel")
	dolicz("LicznikRolek", #przebieg)
	if sukces then
		questPostep(gracz, "ocena_" .. tostring(cel), 1) -- D-280: questy (ocena docelowa udanego ulepszenia)
	end
	-- numer próby (22.12.2026): dwa takie same pudła dawały ten sam napis, a Roblox nie zgłasza wtedy zmiany atrybutu —
	-- poradnik liczył tylko pierwsze i limit rybki.proby_ulepszenia nie działał
	nrUlepszenia += 1
	kontener:SetAttribute("OstatnieUlepszenie", string.format("%s:%s:%s:%s>%s:%s:%d rolek:%d rybek:nr %d", gracz.Name, uid,
		stat, pl.obecna, cel, if sukces then "ok" else "pudlo", #przebieg, koszt, nrUlepszenia))
	if sukces and zalozony then
		publikujMod(gracz)
	end
	local e = L.egzemplarz(st.dane, uid)
	return { ok = true, sukces = sukces, przebieg = przebieg, stat = stat, cel = cel, obecna = pl.obecna, teraz = pl.teraz,
		potem = pl.potem, koszt = koszt, kosztRolki = pl.kosztRolki, rybki = w.zloto,
		przedmiot = if e then widokEgzemplarza(st, e) else nil }
end

local function przyKowalu(gracz)
	local k = workspace:FindFirstChild(K.kontener)
	local m = k and k:FindFirstChild(K.model)
	local e = m and m:FindFirstChild(K.punktE, true)
	if not e or not e:IsA("BasePart") then
		return false, "nieczynna"
	end
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not hrp or not hrp:IsA("BasePart") then
		return false, "za_daleko"
	end
	if (hrp.Position - e.Position).Magnitude > D.limity.odlegloscSt then
		return false, "za_daleko"
	end
	return true, nil
end

local function napisOk(v, maks)
	return type(v) == "string" and #v >= 1 and #v <= maks
end

------------------------------------------------------------------ sprzedaż (D-277, Paweł 15.12.2026)
local SP = D.sprzedaz

-- bronie klasy gracza w pakiecie kowala (tylko odczyt, jak kowalSloty); bez kowala albo jego profilu — 0, czyli
-- ostrożniej: kuźnia nie sprzeda swojej ostatniej broni klasy, choć kowal mógłby mieć jeszcze jakąś
local function broniKowala(gracz, klasa)
	local kw = kowal()
	if not kw then
		return 0
	end
	local ok, v = wolaj(sygnalStanu(S.danePakietu), "czytaj", gracz, K.pakiet)
	if not ok then
		return 0
	end
	local okC, dane = pcall(kw.LK.czyste, kw.DK, v)
	if not okC or type(dane) ~= "table" or type(dane.przedmioty) ~= "table" then
		return 0
	end
	local n = 0
	for id in dane.przedmioty do
		local Pk = kw.DK.przedmioty[id]
		if type(Pk) == "table" and Pk.klasa == klasa and Pk.slot == SP.slotBroni then
			n += 1
		end
	end
	return n
end

-- lista uid od klienta → napisy 1..16 znaków w kolejności (inne pozycje odpadają); nil = nie lista albo absurdalnie
-- długa (wtedy całe żądanie „za_duzo”)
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
		-- Karol 16.12 (D-292): także „skladnik:<id>” (sprzedaż stosu składnika), stąd do 40 znaków
		if type(u) == "string" and #u >= 1 and #u <= 40 then
			w[#w + 1] = u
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

-- sprzedaż: L.sprzedaz (blokady, ceny, nowa tabela) → zapis profilu bez egzemplarzy → Rybki przez StanGracza
-- (Pety „przychod”) → gdy przychód się nie uda, stara tabela wraca do profilu. Sprzedany egzemplarz nigdy nie jest
-- założony, więc wpis Modyfikatory i premie setów się nie zmieniają.
local function sprzedaj(gracz, st, uidy, potwierdzam)
	local klasa = klasaGracza(gracz)
	local w = L.sprzedaz(D, st.dane, klasa, uidy, potwierdzam, broniKowala(gracz, klasa))
	if #w.sprzedane == 0 then
		local powod = pierwszaOdmowa(uidy, w.odmowy) or "nie_masz"
		dolicz("LicznikOdmow")
		return { ok = false, powod = powod, tekst = tekstSprzedazy(powod), zloto = 0, sprzedane = {}, odmowy = w.odmowy }
	end
	local function cofnij(powod, dodatki)
		local odmowy = w.odmowy
		for _, u in w.sprzedane do
			odmowy[u] = powod
		end
		dolicz("LicznikOdmow")
		local o = { ok = false, powod = powod, tekst = tekstSprzedazy(powod), zloto = 0, sprzedane = {}, odmowy = odmowy }
		for k, v in dodatki or {} do
			o[k] = v
		end
		return o
	end
	local stare = st.dane
	if not zapisz(gracz, st, w.dane) then
		return cofnij("blad")
	end
	local okP, p = wolaj(sygnalStanu(S.pety), "przychod", gracz, { ile = w.suma, zrodlo = S.zrodloPrzychodu,
		cel = S.celSprzedazy })
	if not okP or type(p) ~= "table" or p.ok ~= true then
		-- Rybki nie doszły: egzemplarze wracają do profilu (zapis starej tabeli)
		if not zapisz(gracz, st, stare) then
			warn(P .. string.format("%s: Rybki za sprzedaż (%d) nie doszły i nie udało się przywrócić %d egzemplarzy",
				gracz.Name, w.suma, #w.sprzedane))
		end
		return cofnij("nieczynna", { powodStanu = if type(p) == "table" then p.powod else nil })
	end
	dolicz("LicznikSprzedazy")
	dolicz("SprzedanychPrzedmiotow", #w.sprzedane)
	questPostep(gracz, "sprzedaz", #w.sprzedane) -- D-280: questy
	kontener:SetAttribute("OstatniaSprzedaz", string.format("%s:%d szt.:+%d", gracz.Name, #w.sprzedane, w.suma))
	local powod = pierwszaOdmowa(uidy, w.odmowy)
	return { ok = true, zloto = w.suma, sprzedane = w.sprzedane, odmowy = w.odmowy,
		tekst = if powod ~= nil then tekstSprzedazy(powod) else nil, rybki = p.zloto }
end

local AKCJE = { stan = true, szanse = true, wykuj = true, zaloz = true, zdejmij = true, ulepszenie = true, ulepsz = true,
	sprzedaj = true }

local function prosba(gracz, akcja, a, b, c)
	local zegar = os.clock()
	local poprzednio = ostatnie[gracz]
	if poprzednio and zegar - poprzednio < D.limity.odstepS then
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
	if st.zajety then
		return odmowa("zajety")
	end
	if akcja == "stan" then
		return widok(gracz, st)
	elseif akcja == "szanse" then
		if a ~= nil and not napisOk(a, 16) then
			return odmowa("zla_kraina")
		end
		local ok, o = L.ocena(D, st.dane, a, b, premiaDrzewka(gracz))
		if not ok then
			return odmowa(o)
		end
		local sz = okragle(o.szanse)
		local w = { ok = true, kraina = o.kraina, koszt = o.koszt, szanse = sz, unique = sz.unique, gwarancja = o.gwarancja,
			skladnik = o.skladnik, pozycja = o.pozycja, razem = o.razem, szansaWyzej = o.szansaWyzej,
			premiaSkladnikow = o.premiaSkladnikow, premiaLegendary = o.premiaLegendary } -- D-323: punkty Legendary za rzadkie składniki i Strażnika
		-- D-283: podgląd przedmiotu dla okna (slot opcjonalny; zły slot = bez podglądu, nie odmowa)
		if napisOk(c, 16) and table.find(D.sloty, c) then
			local klasa, poziom = klasaGracza(gracz), liczbaAtrybutu(gracz, S.atrybutPoziomu, 1)
			local function widokPodgladu(slot)
				local pg = L.podglad(D, klasa, slot, a, b, poziom)
				if not pg then
					return nil
				end
				local Pd = D.przedmioty[pg.przedmiot]
				return { id = pg.przedmiot, slot = slot, nazwa = Pd.nazwa, ikona = ikona(pg.przedmiot), poziom = Pd.poziom,
					ile = pg.ile, szczebel = pg.szczebel, szczebli = pg.szczebli, szansaWyzej = pg.szansaWyzej,
					nastepny = pg.nastepny, nazwaNastepnego = pg.nastepny and D.przedmioty[pg.nastepny].nazwa or nil }
			end
			w.podglad = widokPodgladu(c)
			-- Karol 16.12, noc: zakładka WEAPONS — okno losuje slot (broń albo druga ręka, po równo; pusta pula → drugi
			-- slot), a gracz bez broni w ręku dostaje zawsze broń (D-280, wykuj niżej). `podglady` = każdy przedmiot, który
			-- może wypaść przy rzucie Common, z szansą slotu w procentach — u Wojownika miecz i tarcza (okno: „50% …”)
			if table.find(D.zakladki.WEAPONS, c) then
				local lista = {}
				for _, s in (if bezBroniWReku(gracz, st) then { SLOT_BRONI } else D.zakladki.WEAPONS) do
					local v = widokPodgladu(s)
					if v then
						table.insert(lista, v)
					end
				end
				for _, v in lista do
					v.szansaSlotu = math.floor(10000 / #lista + 0.5) / 100
				end
				w.podglady = lista
				w.podglad = lista[1] or w.podglad
			end
		end
		return w
	elseif akcja == "wykuj" then
		if a ~= nil and not napisOk(a, 16) then
			return odmowa("zla_kraina")
		end
		if not napisOk(b, 16) then
			return odmowa("zly_slot")
		end
		if type(c) ~= "table" then
			return odmowa("zly_wsad")
		end
		local blisko, powod = przyKowalu(gracz)
		if not blisko then
			return odmowa(powod)
		end
		st.zajety = true
		local ok, w = pcall(wykuj, gracz, st, a, b, c, nil)
		zwolnij(gracz, st)
		if not ok then
			warn(P .. "wykuj: " .. tostring(w))
			return odmowa("blad")
		end
		return w
	elseif akcja == "zaloz" then
		if not napisOk(a, 16) then
			return odmowa("nie_masz")
		end
		return zaloz(gracz, st, a)
	elseif akcja == "ulepszenie" then
		if not napisOk(a, 16) then
			return odmowa("nie_masz")
		end
		local e = L.egzemplarz(st.dane, a)
		if not e then
			return odmowa("nie_masz")
		end
		local podst = cenaPodstawowa(gracz)
		return { ok = true, uid = a, przedmiot = widokEgzemplarza(st, e), statystyki = planyUlepszenia(st, e, podst),
			rybki = liczbaAtrybutu(gracz, S.atrybutZlota, 0), oceny = D.oceny.kolejnosc, szanse = D.oceny.szansaAwansu,
			kosztRolki = L.kosztRolki(D, e, podst), start = D.oceny.start }
	elseif akcja == "ulepsz" then
		if not napisOk(a, 16) then
			return odmowa("nie_masz")
		end
		if not napisOk(b, 16) then
			return odmowa("zla_statystyka")
		end
		if not napisOk(c, 4) then
			return odmowa("zla_ocena")
		end
		local blisko, powod = przyKowalu(gracz)
		if not blisko then
			return odmowa(powod)
		end
		st.zajety = true
		local ok, w = pcall(ulepsz, gracz, st, a, b, c, nil)
		zwolnij(gracz, st)
		if not ok then
			warn(P .. "ulepsz: " .. tostring(w))
			return odmowa("blad")
		end
		return w
	elseif akcja == "sprzedaj" then
		-- (uidy, potwierdzam?) — nic więcej; cena i blokady tylko z profilu; sprzedaż w dowolnym miejscu (D-197)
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
		st.zajety = true
		local ok, w = pcall(sprzedaj, gracz, st, uidy, b == true)
		zwolnij(gracz, st)
		if not ok then
			warn(P .. "sprzedaj: " .. tostring(w))
			return odmowa("blad")
		end
		return w
	end
	if not napisOk(a, 16) then
		return odmowa("nie_zalozony")
	end
	return zdejmij(gracz, st, a)
end

rf.OnServerInvoke = function(gracz, akcja, a, b, c)
	local ok, w = pcall(prosba, gracz, akcja, a, b, c)
	if not ok then
		warn(P .. "Kuznia: " .. tostring(w))
		w = { ok = false, powod = "blad", tekst = T.blad }
	end
	-- sprzedaż: każda odmowa (za_szybko, zajety, nieczynna, zle_argumenty …) w kształcie odpowiedzi sprzedaży
	if akcja == "sprzedaj" and type(w) == "table" and w.ok ~= true and w.odmowy == nil then
		local okF, f = pcall(formaSprzedazy, w, a)
		if okF then
			w = f
		end
	end
	return w
end

-- Enchanter: osobny limit zapytań (okno woła „stan” obu funkcji naraz), ta sama blokada „zajety” co kuźnia
local AKCJE_E = { stan = true, zaklnij = true }

local function prosbaE(gracz, akcja, a, b, c)
	local zegar = os.clock()
	local poprzednio = ostatnieE[gracz]
	if poprzednio and zegar - poprzednio < D.limity.odstepS then
		return odmowa("za_szybko")
	end
	ostatnieE[gracz] = zegar
	if not napisOk(akcja, 16) or not AKCJE_E[akcja] then
		return odmowa("zla_akcja")
	end
	local st = zaladuj(gracz)
	if not st then
		return odmowa("nieczynna")
	end
	if st.zajety then
		return odmowa("zajety")
	end
	if akcja == "stan" then
		return widokEnchantera(gracz, st)
	end
	-- klient wysyła tylko uid; rzadkość, zaklęcie czy cokolwiek więcej = odmowa (rozstrzyga serwer)
	if b ~= nil or c ~= nil then
		return odmowa("zle_argumenty")
	end
	if not napisOk(a, 16) then
		return odmowa("nie_masz")
	end
	if not blisko(gracz, punktMaga()) then
		return odmowa("za_daleko_mag")
	end
	st.zajety = true
	local ok, w = pcall(zaklnij, gracz, st, a, nil)
	zwolnij(gracz, st)
	if not ok then
		warn(P .. "zaklnij: " .. tostring(w))
		return odmowa("blad")
	end
	return w
end

rfE.OnServerInvoke = function(gracz, akcja, a, b, c, d)
	local ok, w = pcall(prosbaE, gracz, akcja, a, b, if d ~= nil then true else c)
	if ok then
		return w
	end
	warn(P .. "Enchanter: " .. tostring(w))
	return { ok = false, powod = "blad", tekst = T.blad }
end

------------------------------------------------------------------ składniki z łupu (Sygnaly/WynikWalki krain)
local pelnych: { [Player]: number } = {} -- D-291: licznik zdarzeń „pełny plecak” gracza (atrybut PlecakPelny się zmienia)
game:GetService("Players").PlayerRemoving:Connect(function(g)
	pelnych[g] = nil
end)

local function lupZWalki(gracz, info)
	if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") or type(info) ~= "table" then
		return nil
	end
	local id, ile = L.lupSkladnikow(D, info.gatunek, info.wynik, los:NextNumber())
	if not id then
		return nil
	end
	-- D-276 (Paweł 14.12.2026): węzeł drzewka LUCKY FIND — atrybut gracza "DrzewkoZnalezisko" (procent, pisze
	-- src/server/SkillTree.server.luau) to szansa na jeden dodatkowy składnik po wygranej walce
	local znal = gracz:GetAttribute("DrzewkoZnalezisko")
	if type(znal) == "number" and znal > 0 and los:NextNumber() < math.min(znal, 50) / 100 then
		ile += 1
		dolicz("LicznikZnalezisk")
	end
	local st = zaladuj(gracz)
	if not st then
		return nil
	end
	if st.zajety then
		table.insert(st.kolejka, { [id] = ile })
		return { id = id, ile = ile, wKolejce = true }
	end
	-- D-291 (Karol 16.12.2026, pytanie 237 c): najwyżej D.skladnikMaks (99) sztuk składnika — nadmiar przepada.
	-- Gdy coś przepadło: atrybut gracza PlecakPelny = "<id>#<n>" (PRZED OstatniLup; karta wyniku walki pisze BAG FULL)
	local przed = st.dane.skladniki[id] or 0
	local nowe = L.dodajSkladniki(D, st.dane, { [id] = ile })
	local dodane = math.max(0, (nowe.skladniki[id] or 0) - przed)
	if dodane < ile then
		pelnych[gracz] = (pelnych[gracz] or 0) + 1
		gracz:SetAttribute("PlecakPelny", string.format("%s#%d", id, pelnych[gracz]))
		dolicz("LicznikPelnegoPlecaka")
	end
	if dodane <= 0 then
		return { id = id, ile = 0, pelny = true }
	end
	if not zapisz(gracz, st, nowe) then
		return nil
	end
	dolicz("LicznikSkladnikow", dodane)
	kontener:SetAttribute("OstatniLup", string.format("%s:%s:%s+%d", gracz.Name, tostring(info.gatunek), id, dodane))
	return { id = id, ile = dodane, pelny = dodane < ile }
end

local podlaczone = {}

local function podlaczWalki()
	for _, nazwa in D.kontenery do
		local k = workspace:FindFirstChild(nazwa)
		local sy = k and k:FindFirstChild("Sygnaly")
		local e = sy and sy:FindFirstChild(D.sygnalWyniku)
		if e and e:IsA("BindableEvent") and not podlaczone[e] then
			podlaczone[e] = true
			e.Destroying:Connect(function()
				podlaczone[e] = nil
			end)
			e.Event:Connect(function(gracz, info)
				local ok, blad = pcall(lupZWalki, gracz, info)
				if not ok then
					warn(P .. "łup składników: " .. tostring(blad))
				end
			end)
		end
	end
	local n = 0
	for _ in podlaczone do
		n += 1
	end
	kontener:SetAttribute("PodlaczoneWalki", n)
end

------------------------------------------------------------------ haczyki testowe (tylko serwer, tylko Studio)
local function graczZ(g)
	return typeof(g) == "Instance" and g:IsA("Player") and g.Parent == Players
end

------------------------------------------------------------------ poradnik v2 (D-280, 15.12.2026)
-- D-280 (15.12.2026, agent Karola w porozumieniu z Pawłem): wydawalna droga poradnika (swiat/poradnik) zamiast haczyków
-- testowych daj_skladniki / daj_tokeny / wykuj_ziarno / zaloz. Tylko serwer (BindableFunction — klient jej nie wywoła),
-- tylko gracz z atrybutem PoradnikTrwa = true (pisze go wyłącznie serwer poradnika), dar najwyżej raz na gracza
-- w sesji serwera (poradnik pamięta w swoim pakiecie profilu, że dar już dał); nic poza składnikiem i tokenem
-- pierwszej krainy.
local DAR_PORADNIKA_MAKS = 6
local ATR_PORADNIKA = "PoradnikTrwa"
local darPoradnika = {} -- [gracz] = true po udanym darze
local sygnalPoradnika = kontener:WaitForChild("Sygnaly"):FindFirstChild("Poradnik")
if not sygnalPoradnika then
	sygnalPoradnika = Instance.new("BindableFunction")
	sygnalPoradnika.Name = "Poradnik"
	sygnalPoradnika.Parent = kontener:WaitForChild("Sygnaly")
end

local function stanDlaPoradnika(gracz, st)
	local bronDoZaklecia = false
	for _, e in st.dane.egzemplarze do
		local Pd = D.przedmioty[e.id]
		if Pd and table.find(D.enchanter.sloty, Pd.slot) then
			bronDoZaklecia = true
		end
	end
	return { ok = true, egzemplarzy = #st.dane.egzemplarze, bronWReku = st.dane.zalozone[SLOT_BRONI] ~= nil,
		bronDoZaklecia = bronDoZaklecia, skladniki = L.kopia(st.dane.skladniki), tokeny = tokeny(gracz, st) }
end

local function darDlaPoradnika(gracz, st, a)
	if gracz:GetAttribute(ATR_PORADNIKA) ~= true then
		return { ok = false, powod = "bez_poradnika" }
	end
	if darPoradnika[gracz] then
		return { ok = false, powod = "juz" }
	end
	local kraina = D.kolejnoscKrain[1]
	if type(a) ~= "table" or a.kraina ~= kraina or type(a.ile) ~= "number" or a.ile < 1 then
		return { ok = false, powod = "zle_argumenty" }
	end
	local Sk = nil
	for _, s in D.skladniki do
		if s.id == a.skladnik and s.kraina == kraina then
			Sk = s
		end
	end
	if not Sk then
		return { ok = false, powod = "zly_skladnik" }
	end
	if st.zajety then
		return { ok = false, powod = "zajety" }
	end
	local cel = math.min(DAR_PORADNIKA_MAKS, math.floor(a.ile))
	local ma = st.dane.skladniki[Sk.id] or 0
	local dodac = math.max(0, cel - ma)
	local w = L.kopia(st.dane)
	if dodac > 0 then
		w = L.dodajSkladniki(D, w, { [Sk.id] = dodac })
	end
	local token = (tokeny(gracz, st)[kraina] or 0) < D.granice.tokenNaWykucie
	if token then
		w.bilansTokenow[kraina] = (w.bilansTokenow[kraina] or 0) + D.granice.tokenNaWykucie
	end
	if (dodac > 0 or token) and not zapisz(gracz, st, w) then
		return { ok = false, powod = "blad" }
	end
	darPoradnika[gracz] = true
	dolicz("LicznikDarowPoradnika")
	return { ok = true, dodano = dodac, token = token, tokeny = tokeny(gracz, st) }
end

-- D-282 (15.12.2026, agent Karola w porozumieniu wg D-280): ciche zabezpieczenie poradnika (swiat/poradnik) — krok
-- kuźni, który długo się nie kończy, kończy serwer poradnika, a gracz ma skończyć z bronią klasy w ręku. Tylko gracz
-- z PoradnikTrwa; broń już w ręku → nic; wykuta broń w plecaku → zakłada ją; inaczej wykucie broni pierwszej krainy
-- z jego składników tej krainy tą samą drogą co okno (plan, wydatek z bonem poradnika, zapis, OstatnieWykucie).
-- Odporne na powtórzenie: drugie wywołanie zastaje broń w ręku.
local function bronDlaPoradnika(gracz, st)
	if gracz:GetAttribute(ATR_PORADNIKA) ~= true then
		return { ok = false, powod = "bez_poradnika" }
	end
	if st.zajety then
		return { ok = false, powod = "zajety" }
	end
	if not bezBroniWReku(gracz, st) then
		return { ok = true, juz = true }
	end
	for _, e in st.dane.egzemplarze do
		local Pd = D.przedmioty[e.id]
		if Pd and Pd.slot == SLOT_BRONI and zalozSamo(gracz, st, e.uid) then
			return { ok = true, zalozono = true }
		end
	end
	local kraina = D.kolejnoscKrain[1]
	local G = D.granice
	local wsad, razem, kluczy = {}, 0, 0
	for _, s in D.skladniki do
		local n = math.min(st.dane.skladniki[s.id] or 0, G.stos, G.max - razem)
		if s.kraina == kraina and n >= 1 and kluczy < G.sloty then
			wsad[s.id] = n
			razem += n
			kluczy += 1
		end
	end
	st.zajety = true
	local ok, w = pcall(wykuj, gracz, st, kraina, SLOT_BRONI, wsad, nil)
	zwolnij(gracz, st)
	if not ok then
		warn(P .. "broń dla poradnika: " .. tostring(w))
		return { ok = false, powod = "blad" }
	end
	if type(w) ~= "table" or w.ok ~= true then
		return { ok = false, powod = if type(w) == "table" then w.powod else "blad" }
	end
	dolicz("LicznikBroniPoradnika")
	return { ok = true, wykuto = true, zalozono = w.zalozonoSamo == true }
end

sygnalPoradnika.OnInvoke = function(polecenie, gracz, a)
	if not graczZ(gracz) then
		return { ok = false, powod = "zly_gracz" }
	end
	local st = zaladuj(gracz)
	if not st then
		return { ok = false, powod = "nieczynna" }
	end
	local ok, w = pcall(function()
		if polecenie == "stan" then
			return stanDlaPoradnika(gracz, st)
		elseif polecenie == "dar" then
			return darDlaPoradnika(gracz, st, a)
		elseif polecenie == "bron" then
			return bronDlaPoradnika(gracz, st) -- D-282
		end
		return { ok = false, powod = "nieznane_polecenie" }
	end)
	if not ok then
		warn(P .. "Poradnik: " .. tostring(w))
		return { ok = false, powod = "blad" }
	end
	return w
end

------------------------------------------------------------------ sklep za Robuxy: STARTER PACK (D-306, 19.12.2026)
-- Karol 19.12 (zadanie: D-306 — STARTER PACK): Sygnaly/Sklep (BindableFunction, tylko serwer — klient jej nie wywoła;
-- woła ją wyłącznie src/server/SklepRobux, gdy gracz ma karnet STARTER PACK). ("starter", gracz) → broń Rare
-- najniższego poziomu z puli klasy gracza w pierwszej krainie, KAŻDA statystyka z oceną B, bez losowania (rozrzut ze
-- środka przedziału). Egzemplarz ma uid "STARTER": drugie wywołanie nic nie daje ({ ok = true, juz = true }).
-- Pełny plecak → { ok = false, powod = "pelno" } (sklep ponawia później). Flagę „broń dana” trzyma pakiet sklep_robux.
local UID_STARTERA = "STARTER"
local OCENA_STARTERA = "B"
local RZADKOSC_STARTERA = "rare"
local sygnalSklepu = kontener:WaitForChild("Sygnaly"):FindFirstChild("Sklep")
if not sygnalSklepu then
	sygnalSklepu = Instance.new("BindableFunction")
	sygnalSklepu.Name = "Sklep"
	sygnalSklepu.Parent = kontener:WaitForChild("Sygnaly")
end

local function bronStartera(gracz, st)
	for _, e in st.dane.egzemplarze do
		if e.uid == UID_STARTERA then
			return { ok = true, juz = true, przedmiot = widokEgzemplarza(st, e) }
		end
	end
	if st.zajety then
		return { ok = false, powod = "zajety" }
	end
	if #st.dane.egzemplarze >= D.egzemplarzeMaks then
		return { ok = false, powod = "pelno" }
	end
	local kraina = D.kolejnoscKrain[1]
	local pid = nil
	for _, id in L.pula(D, klasaGracza(gracz), SLOT_BRONI, kraina) do
		local Pd = D.przedmioty[id]
		if Pd and Pd.slot == SLOT_BRONI and (pid == nil or (Pd.poziom or 1) < (D.przedmioty[pid].poziom or 1)) then
			pid = id
		end
	end
	if not pid then
		return { ok = false, powod = "brak_broni" }
	end
	local losy = {}
	for i = 1, 6 + 2 * #D.statystyki do
		losy[i] = 0.5
	end
	local rz = L.rzutStatystyk(D, pid, RZADKOSC_STARTERA, kraina, losy)
	for s in rz.oceny do
		rz.oceny[s] = OCENA_STARTERA
		rz.statystyki[s] = L.wartoscOceny(D, pid, RZADKOSC_STARTERA, kraina, s, OCENA_STARTERA, s == rz.dod, rz.bazy)
	end
	local w = L.kopia(st.dane)
	local e = { uid = UID_STARTERA, id = pid, rzadkosc = RZADKOSC_STARTERA, kraina = kraina, kiedy = os.time(),
		statystyki = rz.statystyki, oceny = rz.oceny, dod = rz.dod, bazy = rz.bazy, rozrzut = rz.rozrzut }
	table.insert(w.egzemplarze, e)
	w.odkryte[pid] = true
	if not zapisz(gracz, st, w) then
		return { ok = false, powod = "blad" }
	end
	dolicz("LicznikStarterow")
	return { ok = true, przedmiot = widokEgzemplarza(st, e) }
end

-- D-333 (Paweł 24.12.2026): legendarny set klasy za Robuxy — Sygnaly/Sklep ("set", gracz, id setu z Shared.SklepRobuxDane).
-- Woła ją tylko src/server/SklepRobux, gdy gracz ma karnet setu. Części mają stałe uid i statystyki (D.setySklepu,
-- L.nadajSet): ponowne wywołanie niczego nie dubluje, a część sprzedana nie wraca. Set idzie do plecaka niezależnie od klasy
-- gracza (egzemplarze wszystkich klas są w jednej liście; założy go tylko klasa setu). Odpowiedź: { ok = true, nowe, brak = 0 }
-- albo { ok = false, powod = "pelno", nowe, brak } (plecak pełny: dano `nowe` części, resztę dołoży następne wywołanie),
-- "zajety" (trwa kucie), "zly_set", "blad" (zapis odrzucony — nic nie dano).
local function setZaRobuxy(gracz, st, sid)
	if type(sid) ~= "string" or D.setySklepu[sid] == nil then
		return { ok = false, powod = "zly_set" }
	end
	if st.zajety then
		return { ok = false, powod = "zajety" }
	end
	local w, nowe, brak = L.nadajSet(D, st.dane, sid, os.time())
	if nowe > 0 then
		if not zapisz(gracz, st, w) then
			return { ok = false, powod = "blad" }
		end
		dolicz("LicznikSetowSklepu")
	end
	if brak > 0 then
		return { ok = false, powod = "pelno", nowe = nowe, brak = brak }
	end
	return { ok = true, nowe = nowe, brak = 0 }
end

-- skrót testera (23.12.2026, swiat/panel_admina „tester_gor”; uprawnienia sprawdza panel): komplet Epic podanej krainy
-- dla klasy gracza, od razu założony. Slot z przedmiotem tej krainy (albo dalszej) co najmniej Epic zostaje, więc drugie
-- użycie niczego nie dubluje; poprzednie przedmioty zostają w plecaku. Przedmiot = najwyższy szczebel Epic w puli slotu.
local RZADKOSC_TESTERA = "epic"

local function nrNaLiscie(lista, v): number
	return table.find(lista, v) or 0
end

local function zestawTestera(gracz, st, kraina)
	if type(kraina) ~= "string" or D.krainy[kraina] == nil then
		return { ok = false, powod = "zla_kraina" }
	end
	if st.zajety then
		return { ok = false, powod = "zajety" }
	end
	local kolejnosc = D.rzadkosci.kolejnosc
	local klasa = klasaGracza(gracz)
	local w = L.kopia(st.dane)
	local losy = {}
	for i = 1, 6 + 2 * #D.statystyki do
		losy[i] = 0.5
	end
	local ile = 0
	for _, slot in D.sloty do
		local e = if w.zalozone[slot] then L.egzemplarz(w, w.zalozone[slot]) else nil
		local dobry = e ~= nil and D.przedmioty[e.id].klasa == klasa
			and nrNaLiscie(D.kolejnoscKrain, e.kraina) >= nrNaLiscie(D.kolejnoscKrain, kraina)
			and nrNaLiscie(kolejnosc, e.rzadkosc) >= nrNaLiscie(kolejnosc, RZADKOSC_TESTERA)
		local pid = nil
		if not dobry then
			for _, grupa in D.stopnieRzadkosci[RZADKOSC_TESTERA] or {} do
				local szczeble = L.drabina(D, L.pula(D, klasa, slot, kraina), grupa)
				if #szczeble > 0 then
					pid = szczeble[#szczeble][1]
					break
				end
			end
		end
		if pid then
			if #w.egzemplarze >= D.egzemplarzeMaks then
				return { ok = false, powod = "pelno" }
			end
			local rz = L.rzutStatystyk(D, pid, RZADKOSC_TESTERA, kraina, losy)
			local nowy = { uid = "K" .. tostring(w.nastepny), id = pid, rzadkosc = RZADKOSC_TESTERA, kraina = kraina,
				kiedy = os.time(), statystyki = rz.statystyki, oceny = rz.oceny, dod = rz.dod, bazy = rz.bazy, rozrzut = rz.rozrzut }
			w.nastepny += 1
			table.insert(w.egzemplarze, nowy)
			w.odkryte[pid] = true
			w.zalozone[slot] = nowy.uid
			ile += 1
		end
	end
	if ile > 0 then
		if not zapisz(gracz, st, w) then
			return { ok = false, powod = "blad" }
		end
		publikujMod(gracz)
		dolicz("LicznikZestawowTestera")
	end
	return { ok = true, ile = ile }
end

-- Paweł 1.01.2027 (nagroda trzeciego dnia i nagrody rankingu pojedynków): Sygnaly/Sklep ("losowy", gracz, rzadkość) → losowy
-- przedmiot klasy gracza tej rzadkości, niezałożony. Kraina = najdalsza, w której jest coś na poziom gracza; przedmiot nie
-- przekracza jego poziomu (gdy nic nie pasuje — najniższy z pierwszej krainy). Woła tylko src/server/NagrodyWspolne.
local function losowyPrzedmiot(gracz, st, rzadkosc)
	local grupy = type(rzadkosc) == "string" and D.stopnieRzadkosci[rzadkosc]
	if not grupy then
		return { ok = false, powod = "zla_rzadkosc" }
	end
	if st.zajety then
		return { ok = false, powod = "zajety" }
	end
	if #st.dane.egzemplarze >= D.egzemplarzeMaks then
		return { ok = false, powod = "pelno" }
	end
	local klasa, poziom = klasaGracza(gracz), liczbaAtrybutu(gracz, S.atrybutPoziomu, 1)
	local pid, kraina, najnizszy = nil, nil, nil
	for i = #D.kolejnoscKrain, 1, -1 do
		local k = D.kolejnoscKrain[i]
		for _, grupa in grupy do
			local pasuje = {}
			for _, slot in D.sloty do
				for _, id in L.pula(D, klasa, slot, k) do
					local Pd = D.przedmioty[id]
					if Pd and table.find(grupa, Pd.stopien) then
						if (Pd.poziom or 1) <= poziom then
							table.insert(pasuje, id)
						elseif i == 1 and (najnizszy == nil or Pd.poziom < D.przedmioty[najnizszy].poziom) then
							najnizszy = id
						end
					end
				end
			end
			if #pasuje > 0 then
				pid, kraina = pasuje[math.min(#pasuje, math.floor(los:NextNumber() * #pasuje) + 1)], k
				break
			end
		end
		if pid then
			break
		end
	end
	if not pid then
		pid, kraina = najnizszy, D.kolejnoscKrain[1]
	end
	if not pid then
		return { ok = false, powod = "brak_przedmiotu" }
	end
	local losy = {}
	for i = 1, 6 + 2 * #D.statystyki do
		losy[i] = los:NextNumber()
	end
	local rz = L.rzutStatystyk(D, pid, rzadkosc, kraina, losy)
	local w = L.kopia(st.dane)
	local e = { uid = "K" .. tostring(w.nastepny), id = pid, rzadkosc = rzadkosc, kraina = kraina, kiedy = os.time(),
		statystyki = rz.statystyki, oceny = rz.oceny, dod = rz.dod, bazy = rz.bazy, rozrzut = rz.rozrzut }
	w.nastepny += 1
	table.insert(w.egzemplarze, e)
	w.odkryte[pid] = true
	if not zapisz(gracz, st, w) then
		return { ok = false, powod = "blad" }
	end
	dolicz("LicznikNagrodLosowych")
	return { ok = true, przedmiot = widokEgzemplarza(st, e) }
end

sygnalSklepu.OnInvoke = function(polecenie, gracz, arg)
	if not graczZ(gracz) then
		return { ok = false, powod = "zly_gracz" }
	end
	local st = zaladuj(gracz)
	if not st then
		return { ok = false, powod = "nieczynna" }
	end
	local ok, w = pcall(function()
		if polecenie == "starter" then
			return bronStartera(gracz, st)
		elseif polecenie == "set" then
			return setZaRobuxy(gracz, st, arg) -- D-333
		elseif polecenie == "losowy" then
			return losowyPrzedmiot(gracz, st, arg)
		elseif polecenie == "zestaw_testera" then
			return zestawTestera(gracz, st, arg)
		end
		return { ok = false, powod = "nieznane_polecenie" }
	end)
	if not ok then
		warn(P .. "Sklep: " .. tostring(w))
		return { ok = false, powod = "blad" }
	end
	return w
end

sterowanie.OnInvoke = function(polecenie, gracz, a, b, c, d)
	if polecenie == "zgodnosc" then
		local ok, n, zle = L.sprawdzPrzypadki(D, PRZYPADKI)
		return { ok = ok, n = n, zle = zle }
	end
	if not graczZ(gracz) then
		return { ok = false, powod = "zly_gracz" }
	end
	local st = zaladuj(gracz)
	if not st then
		return { ok = false, powod = "nieczynna" }
	end
	if polecenie == "stan" then
		local w = widok(gracz, st)
		w.dane = L.kopia(st.dane)
		return w
	elseif polecenie == "daj_skladniki" then
		if type(a) ~= "table" then
			return { ok = false, powod = "zly_wsad" }
		end
		local wsad = {}
		for _, Sk in D.skladniki do
			local n = a[Sk.id]
			if type(n) == "number" and n >= 1 and n <= D.testy.skladnikowMaks then
				wsad[Sk.id] = math.floor(n)
			end
		end
		return { ok = zapisz(gracz, st, L.dodajSkladniki(D, st.dane, wsad)), skladniki = L.kopia(st.dane.skladniki) }
	elseif polecenie == "daj_tokeny" then
		if type(a) ~= "string" or D.krainy[a] == nil or type(b) ~= "number" or b < 1 or b > D.testy.tokenowMaks then
			return { ok = false, powod = "zle_argumenty" }
		end
		local w = L.kopia(st.dane)
		w.bilansTokenow[a] = (w.bilansTokenow[a] or 0) + math.floor(b)
		return { ok = zapisz(gracz, st, w), tokeny = tokeny(gracz, st) }
	elseif polecenie == "wykuj_ziarno" then
		if type(a) ~= "number" or type(d) ~= "table" then
			return { ok = false, powod = "zle_argumenty" }
		end
		if st.zajety then
			return odmowa("zajety")
		end
		st.zajety = true
		local ok, w = pcall(wykuj, gracz, st, b, c, d, a)
		zwolnij(gracz, st)
		return if ok then w else { ok = false, powod = "blad", tekst = tostring(w) }
	elseif polecenie == "lup" then
		return { ok = true, lup = lupZWalki(gracz, { gatunek = a, wynik = b }) }
	elseif polecenie == "zaloz" then
		return zaloz(gracz, st, a)
	elseif polecenie == "zdejmij" then
		return zdejmij(gracz, st, a)
	elseif polecenie == "mod" then
		local klasa = klasaGracza(gracz)
		local sloty, bez, blok = kowalSloty(gracz, klasa)
		return { ok = true, mod = L.mod(D, st.dane, klasa, sloty, bez, blok), kowal = sloty, kowalBezTarczy = bez,
			wyslany = st.modNapis }
	elseif polecenie == "zaklnij_ziarno" then
		if type(a) ~= "number" or type(b) ~= "string" then
			return { ok = false, powod = "zle_argumenty" }
		end
		if st.zajety then
			return odmowa("zajety")
		end
		st.zajety = true
		local ok, w = pcall(zaklnij, gracz, st, b, a)
		zwolnij(gracz, st)
		return if ok then w else { ok = false, powod = "blad", tekst = tostring(w) }
	elseif polecenie == "enchanter" then
		return widokEnchantera(gracz, st)
	elseif polecenie == "daj_przedmiot" then
		-- (gracz, id, rzadkosc, kraina, ziarno?) — egzemplarz do prób sprzedaży (D-277): bez Rybek, składników i tokenu;
		-- statystyki i oceny jak przy wykuciu (L.rzutStatystyk), losy z ziarna (domyślnie 1)
		if type(a) ~= "string" or D.przedmioty[a] == nil or type(b) ~= "string" or D.rzadkosci[b] == nil
			or type(c) ~= "string" or D.krainy[c] == nil or (d ~= nil and type(d) ~= "number") then
			return { ok = false, powod = "zle_argumenty" }
		end
		if #st.dane.egzemplarze >= D.egzemplarzeMaks then
			return { ok = false, powod = "pelno" }
		end
		local r = Random.new(d or 1)
		local losy = {}
		for i = 1, 5 + 2 * #D.statystyki do
			losy[i] = r:NextNumber()
		end
		local rz = L.rzutStatystyk(D, a, b, c, losy)
		local w = L.kopia(st.dane)
		local e = { uid = "K" .. tostring(w.nastepny), id = a, rzadkosc = b, kraina = c, kiedy = os.time(),
			statystyki = rz.statystyki, oceny = rz.oceny, dod = rz.dod, bazy = rz.bazy, rozrzut = rz.rozrzut }
		w.nastepny += 1
		table.insert(w.egzemplarze, e)
		w.odkryte[a] = true
		if not zapisz(gracz, st, w) then
			return { ok = false, powod = "blad" }
		end
		return { ok = true, przedmiot = widokEgzemplarza(st, e) }
	end
	return { ok = false, powod = "nieznane_polecenie" }
end

------------------------------------------------------------------ gracze i pętla
Players.PlayerRemoving:Connect(function(gracz)
	stany[gracz] = nil
	ostatnie[gracz] = nil
	ostatnieE[gracz] = nil
	darPoradnika[gracz] = nil -- D-280
end)

podlaczWalki()
kontener:SetAttribute("SerwerKuzniGotowy", true)

task.spawn(function()
	local licznik = 0
	while true do
		task.wait(2)
		licznik += 1
		if licznik % 3 == 1 then
			podlaczWalki()
		end
		for _, gracz in Players:GetPlayers() do
			local st = stany[gracz] or zaladuj(gracz)
			if st and not st.zajety then
				local ok, blad = pcall(publikujMod, gracz)
				if not ok then
					warn(P .. "modyfikatory: " .. tostring(blad))
				end
			end
		end
	end
end)
