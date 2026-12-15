--[[
	SerwerPoradnika — poradnik v2 (przebieg Karola z 14.12.2026 + jego dopisek tego dnia: ulepszanie oceny, biżuteria,
	drzewko; Script, RunContext = Server, w kontenerze Workspace/Poradnik; budowa: swiat/poradnik/zbuduj.py).
	OD 15.12.2026 (D-280) DO WYDANIA: poradnik dostaje każdy nowy gracz (kto — L.czyUruchomic: bez wpisu poradnika
	w profilu i bez postępu; nie po ukończeniu ani po SKIP TUTORIAL; nie w próbach gry ze znacznikiem próby StanGracza
	ZapisProbaDo, chyba że kontener ma PoradnikWProbie = true). Strażnik Studio niżej zdejmuje tools/publikacja_bc.py
	w wersji do wydania. Kuźnia: tylko jej wydawalny sygnał Sygnaly/Poradnik ("stan", "dar" — plik Pawła, D-280), bez
	haczyków testowych; pierwszą broń (slot broni, założona) daje sama kuźnia każdemu graczowi bez broni w ręku.
	Ponowne wejście: krok z profilu (pakiet poradnika), dary (składniki, Diamenty) najwyżej raz na profil; pierwsza
	wiadomość "krok" po starcie ma wejscie = true (klient zaczyna krok od nowa — także przeniesienie do celu).

	JEDNA mechanika kroku (D.etapy[krok]): cel w świecie (D.cele), bon na darmowy wydatek (Sygnaly/SterowanieSerwera
	StanGracza, „bon” — opcjonalnie do ceny jednej sakwy), dar (Diamenty dokładnie na pierwszy węzeł drzewka — drzewko
	Pawła płaci z atrybutu Gems, bonu nie widzi), przygotowanie (nazwany haczyk niżej) i warunek końca:
		atrybut_gracza        — atrybut gracza = true (BramaOtwarta);
		atrybut_gracza_rosnie — liczba rośnie względem wejścia w krok (PetyLiczba);
		atrybut_gracza_zmiana — wartość inna niż przy wejściu w krok (SkillTree);
		atrybut_kontenera     — atrybut „<gracz>:…” kontenera innego pakietu (Kuznia.OstatnieWykucie / OstatnieUlepszenie /
		                        OstatnieZaklecie, Bizuteria.OstatnieOtwarcie); „ponow” (pudło koła) = bon wraca;
		walka                 — wygrana z gatunkiem D.walka.gatunek (LasPasGra/Sygnaly/WynikWalki); po niej składniki
		                        do D.kuznia.ile_skladnika i token (kuźnia, Sygnaly/Poradnik "dar" — raz na profil);
		pakiet                — zmiana podpisu pól pakietu profilu (questy: śledzone i odebrane; sprawdzane co obieg pętli);
		klient                — zgłoszenie klienta („plansza”, „pozegnanie”).
	„bez_nil” przy atrybut_gracza_zmiana: liczy się tylko zmiana jednej wartości na inną (MistrzPole nil → 1 to nie rzut).
	„potem” = nazwany haczyk po końcu kroku (pierwsza_bron: wyskok „WEAPON EQUIPPED!”, gdy kuźnia założyła pierwszą broń).
	Przeniesienie (D.skok, Karol 14.12: „żebym się teleportował… zamiast chodzić”): klient po kroku czeka na koniec
	scenek, okien i wyskoków, ściemnia ekran i wysyła "skok"; serwer stawia postać przy celu kroku przodem do niego
	(RequestStreamAroundAsync, potem PivotTo — jak swiat/teleport_chmury), raz na wejście w krok, tylko gdy gracz jest
	dalej niż D.skok.min_odl. Krok „krol”: położenie króla od klienta, przyjęte tylko blisko bramy.
	Stan w profilu: Sygnaly/DanePakietu StanGracza, pakiet D.pakiet = { v, krok, koniec, pominiety, dary }. Atrybut
	kontenera PoradnikOdNowa = true: w Studio konto z atrybutu D.atrybuty.konto zaczyna od zera przy każdym wejściu
	(brama zamknięta tylko w pamięci serwera bramy — atrybut gracza BramaOdNowa); poza Studio nic nie znaczy. Na czas
	poradnika atrybut gracza PoradnikTrwa = true (wskazówki celu swiat/wskazowki_gry milkną, łup kowala czeka, kuźnia
	przyjmuje "dar").
	Zdalne/ZdarzeniaPoradnika: serwer → klient "krok", { id, nr, razem, cel, krol, skok, skokDo, wejscie } · "nagroda",
	{ ile } · "rada", id · "skok", { ok, powod?, krok } · "koniec", { pominiety }; klient → serwer "gotowy" · "plansza" ·
	"pozegnanie" · "pomin" (SKIP TUTORIAL po potwierdzeniu; każde najwyżej co D.czasy.odstep_zdarzen_s) · "skok",
	położenie króla? (raz na krok).
	Haczyk testowy Sygnaly/SterowanieProby: ("stan", gracz?) · ("zdarzenie", gracz?, nazwa) · ("krok", gracz?, krok)
	· ("start", gracz?) · ("ponownie", gracz?) — jak ponowne wejście: stan z profilu · ("pomin", gracz?) — tylko w próbach.
]]
if not game:GetService("RunService"):IsStudio() then
	script.Parent:Destroy()
	return
end

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local kontener = script.Parent
local moduly = kontener:WaitForChild("Moduly")
local D = require(moduly:WaitForChild("DanePoradnika"))
local L = require(moduly:WaitForChild("LogikaPoradnika"))
local zdarzenia = kontener:WaitForChild("Zdalne"):WaitForChild("ZdarzeniaPoradnika")
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieProby") -- = dane.py → proby.serwer
-- @/proby

local A = D.atrybuty
local P = D.prefiks
local UP = Vector3.yAxis

local okL, nL, bledyL = L.sprawdzPrzypadki(D)
kontener:SetAttribute(A.zgodnosc, if okL then string.format("OK %d/%d", nL, nL) else "BŁĄD: " .. table.concat(bledyL, ", "))
if not okL then
	warn(P .. "logika ≠ przypadki wzorcowe: " .. table.concat(bledyL, ", "))
end

------------------------------------------------------------------ pomocnicze (cudze instancje tylko czytamy)
local function sciezka(tekst)
	local o = workspace
	for _, n in string.split(tekst, "/") do
		o = o and o:FindFirstChild(n)
	end
	return o
end

local function sygnal(nazwaKontenera, nazwa)
	local k = workspace:FindFirstChild(nazwaKontenera)
	local s = k and k:FindFirstChild("Sygnaly")
	local f = s and s:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function wolaj(f, a, b, c, d, e, g)
	if not f then
		return nil
	end
	local ok, w = pcall(function()
		return f:Invoke(a, b, c, d, e, g)
	end)
	if not ok then
		warn(P .. "wywołanie " .. f:GetFullName() .. ": " .. tostring(w))
		return nil
	end
	return w
end

local function punkt(o)
	if not o then
		return nil
	end
	if o:IsA("BasePart") then
		return o.Position
	elseif o:IsA("Model") then
		return o:GetPivot().Position
	end
	return nil
end

local function poziomo(v)
	local w = Vector3.new(v.X, 0, v.Z)
	return if w.Magnitude > 1e-3 then w.Unit else Vector3.new(0, 0, 1)
end

local function parametryPromienia()
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	local postacie = {}
	for _, g in Players:GetPlayers() do
		if g.Character then
			table.insert(postacie, g.Character)
		end
	end
	par.FilterDescendantsInstances = postacie
	par.RespectCanCollide = true
	return par
end

-- miejsce króla obok celu: pierwsze z kandydatów (bok z danych, potem drugi bok, potem prosto przed celem), do którego
-- od miejsca gracza nic nie zasłania na wysokości piersi i pod którym jest ziemia na wysokości stoiska (nie dach)
local function miejsceKrola(st, kier, bok, przod)
	local par = parametryPromienia()
	local prawo = kier:Cross(UP)
	for _, k in { { bok, przod }, { -bok, przod }, { 0, przod + 3 } } do
		local m = st + prawo * k[1] + kier * k[2]
		local a, b = st + UP * 3, m + UP * 3
		local zaslona = workspace:Raycast(a, b - a, par)
		local g = workspace:Raycast(m + UP * 4, -UP * 12, par)
		if not zaslona and g and math.abs(g.Position.Y - st.Y) < 2 then
			return g.Position
		end
	end
	local g = workspace:Raycast(st + prawo * bok + kier * przod + UP * 4, -UP * 12, par)
	return if g then g.Position else st + prawo * bok + kier * przod
end

-- moduł danych innego pakietu (tylko odczyt, np. cena sakwy, koszt węzła drzewka)
local function modul(korzen, nazwa)
	local m = korzen and korzen:FindFirstChild(nazwa, true)
	if not (m and m:IsA("ModuleScript")) then
		return nil
	end
	local ok, w = pcall(require, m)
	return if ok then w else nil
end

------------------------------------------------------------------ stan graczy
local stany = {} -- [gracz] = { st = { krok, koniec, pominiety, dary }, aktywny, odNowa, przed, bonCzas, ostatnie, skoki }
local SG = D.stan_gracza

local function zapiszProfil(gracz, w)
	local r = wolaj(sygnal(SG.kontener, SG.dane), "zapisz", gracz, D.pakiet, L.doProfilu(D, w.st))
	if type(r) ~= "table" or r.ok ~= true then
		warn(P .. "zapis kroku w profilu nie wyszedł: " .. tostring(type(r) == "table" and r.powod or r))
	end
end

local function czytajProfil(gracz)
	return wolaj(sygnal(SG.kontener, SG.dane), "czytaj", gracz, D.pakiet)
end

local function czekajNaProfil(gracz)
	local t0 = os.clock()
	while gracz.Parent == Players and os.clock() - t0 < SG.maks_s do
		local v = gracz:GetAttribute(SG.wczytany)
		if v == true or (v == nil and os.clock() - t0 >= SG.czekaj_s) then
			return true
		end
		task.wait(0.25)
	end
	return gracz.Parent == Players
end

-- kuźnia (plik Pawła): wydawalny sygnał Sygnaly/Poradnik — "stan" (egzemplarze, broń w ręku) i "dar" (D-280)
local function kuznia(a, b, c)
	return wolaj(sygnal(D.kuznia.kontener, D.kuznia.sygnal), a, b, c)
end

-- bon na darmową akcję kroku (stan gracza); maks_sakwa = cena jednej sakwy krainy z danych biżuterii
local function ustawBon(gracz, krok)
	local f = sygnal(SG.kontener, SG.sterowanie)
	wolaj(f, "bon", gracz, nil)
	local e = D.etapy[krok]
	local b = e and e.bon
	if b then
		local info = { zrodlo = b.zrodlo, cel = b.cel, s = D.bon_s }
		if b.maks_sakwa then
			local DB = modul(workspace:FindFirstChild(D.bizuteria.kontener), D.bizuteria.dane)
			local k = DB and DB.krainy and DB.krainy[b.maks_sakwa]
			info.maks = if k and type(k.cena) == "number" then k.cena else nil
		end
		local r = wolaj(f, "bon", gracz, info)
		if type(r) ~= "table" or r.ok ~= true then
			warn(P .. "bon na " .. b.cel .. " nie wszedł: " .. tostring(type(r) == "table" and r.powod or r))
		end
	end
	local w = stany[gracz]
	if w then
		w.bonCzas = os.clock()
	end
end

-- cel kroku (położenie z instancji) i miejsce króla obok celu (znacznik miasteczka: stoisko i front budynku)
local function cel(klucz)
	local C = klucz and D.cele[klucz]
	if not C then
		return nil, nil
	end
	local p = punkt(sciezka(C.sciezka))
	local krolCf = nil
	if C.krol_jak then
		-- król stoi tam, gdzie przy innym celu (karczma: karczmarz i mistrz gier) — zostaje na miejscu
		local _, k = cel(C.krol_jak)
		krolCf = k
		if not p and C.stoisko then
			p = Vector3.new(C.stoisko[1], C.stoisko[2], C.stoisko[3])
		end
	elseif C.stoisko and C.kier then
		local st = Vector3.new(C.stoisko[1], C.stoisko[2], C.stoisko[3])
		local kier = poziomo(Vector3.new(C.kier[1], 0, C.kier[3]))
		local baza = if C.baza then Vector3.new(C.baza[1], C.baza[2], C.baza[3]) else st
		local g = miejsceKrola(baza, kier, C.krol_bok, C.krol_przod)
		krolCf = CFrame.lookAt(g, g + kier)
		p = p or st
	elseif C.od and p then
		local q = punkt(sciezka(C.od))
		local kier = if q then poziomo(q - p) else Vector3.xAxis
		local podstawa = Vector3.new(p.X, p.Y, p.Z)
		local g = miejsceKrola(podstawa, kier, C.krol_bok, C.krol_odl)
		krolCf = CFrame.lookAt(g, g + kier)
	end
	return p, krolCf
end

-- miejsce przeniesienia przy celu: stoisko ze znacznika miasteczka (tam staje gracz przy E) albo skok_odl przed celem
-- od strony „od” (jajko: od bramy); → punkt, na co patrzeć | nil
local function miejsceSkoku(klucz)
	local C = klucz and D.cele[klucz]
	if not C then
		return nil, nil
	end
	local p = punkt(sciezka(C.sciezka))
	if C.stoisko then
		local st = Vector3.new(C.stoisko[1], C.stoisko[2], C.stoisko[3])
		local patrz = p or (if C.kier then st - Vector3.new(C.kier[1], 0, C.kier[3]) else st + Vector3.zAxis)
		return st, patrz
	elseif C.od and p then
		local q = punkt(sciezka(C.od))
		local kier = if q then poziomo(q - p) else Vector3.xAxis
		return p + kier * (C.skok_odl or 6), p
	end
	return nil, nil
end

local function czySkok(krok)
	if krok == D.kroki[1] then
		return true -- krok „krol”: klient sam ocenia odległość od króla
	end
	local e = D.etapy[krok]
	return e ~= nil and e.cel ~= nil and e.swiat ~= false
end

local function wyslij(gracz, w)
	local e = D.etapy[w.st.krok] or {}
	local p, krolCf = cel(e.cel)
	if e.swiat == false then
		p = nil
	end
	local skok = czySkok(w.st.krok) and not (w.skoki and w.skoki[w.st.krok])
	local skokDo = if skok and e.cel then miejsceSkoku(e.cel) else nil
	-- wejscie: pierwsza wiadomość po starcie poradnika (ponowne wejście) — klient zaczyna krok od nowa
	zdarzenia:FireClient(gracz, "krok", { id = w.st.krok, nr = L.numer(D, w.st.krok), razem = D.widoczne, cel = p, krol = krolCf,
		skok = skok, skokDo = skokDo, wejscie = w.wejscie == true })
	w.wejscie = false
end

------------------------------------------------------------------ przeniesienie (D.skok)
local function wolneMiejsce(poz, korzen)
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	local postacie = {}
	for _, g in Players:GetPlayers() do
		if g.Character then
			table.insert(postacie, g.Character)
		end
	end
	op.FilterDescendantsInstances = postacie
	op.RespectCanCollide = true
	local wys = korzen.Size.Y * 2.2
	return #workspace:GetPartBoundsInBox(CFrame.new(poz + Vector3.new(0, wys * 0.12, 0)), Vector3.new(2.2, wys * 0.8, 2.2), op) == 0
end

-- punkt na ziemi przy celu (środek, potem pierścienie D.skok.pierscienie) z wolnym miejscem na postać
local function naZiemi(cel, hum, korzen)
	local S = D.skok
	local par = parametryPromienia()
	local h = if hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight + korzen.Size.Y / 2 else 3
	local proby = { Vector3.zero }
	for _, r in S.pierscienie do
		for i = 0, 7 do
			local a = math.rad(i * 45)
			table.insert(proby, Vector3.new(math.cos(a) * r, 0, math.sin(a) * r))
		end
	end
	for _, d in proby do
		local q = cel + d
		local g = workspace:Raycast(q + UP * 4, -UP * 14, par)
		if g then
			local poz = Vector3.new(q.X, g.Position.Y + h + S.zapas_y, q.Z)
			if wolneMiejsce(poz, korzen) then
				return poz
			end
		end
	end
	return nil
end

local function przenies(gracz, w, krolPoz)
	local S = D.skok
	local krok = w.st.krok
	if w.skoki[krok] then
		return { ok = false, powod = "juz" }
	end
	local postac = gracz.Character
	local hum = postac and postac:FindFirstChildOfClass("Humanoid")
	local korzen = postac and postac:FindFirstChild("HumanoidRootPart")
	if not (hum and korzen and korzen:IsA("BasePart") and hum.Health > 0) then
		return { ok = false, powod = "brak_postaci" }
	end
	if korzen.Anchored then
		return { ok = false, powod = "postac_zajeta" } -- scenka innego pakietu
	end
	local cel, patrz
	if krok == D.kroki[1] then
		local brama = punkt(sciezka(D.brama.punkt))
		if typeof(krolPoz) ~= "Vector3" or not brama or (krolPoz - brama).Magnitude > S.krol_od_bramy then
			return { ok = false, powod = "zly_krol" }
		end
		if (korzen.Position - krolPoz).Magnitude <= S.krol_min then
			w.skoki[krok] = true
			return { ok = false, powod = "blisko" }
		end
		cel, patrz = krolPoz + poziomo(korzen.Position - krolPoz) * S.krol_przed, krolPoz
	else
		if not czySkok(krok) then
			return { ok = false, powod = "bez_celu" }
		end
		cel, patrz = miejsceSkoku(D.etapy[krok].cel)
		if not cel then
			return { ok = false, powod = "brak_miejsca" }
		end
	end
	local p0 = korzen.Position
	if Vector3.new(p0.X - cel.X, 0, p0.Z - cel.Z).Magnitude <= S.min_odl then
		w.skoki[krok] = true
		return { ok = false, powod = "blisko" }
	end
	local poz = naZiemi(cel, hum, korzen)
	if not poz then
		return { ok = false, powod = "brak_ziemi" }
	end
	w.skoki[krok] = true
	pcall(function()
		gracz:RequestStreamAroundAsync(poz, S.strumien_s)
	end)
	if postac.Parent == nil or gracz.Character ~= postac or hum.Health <= 0 then
		return { ok = false, powod = "brak_postaci" }
	end
	if hum.SeatPart then
		hum.Sit = false
		task.wait()
	end
	local naWprost = Vector3.new(patrz.X, poz.Y, patrz.Z)
	if (naWprost - poz).Magnitude < 0.1 then
		naWprost = poz - Vector3.zAxis
	end
	postac:PivotTo(CFrame.lookAt(poz, naWprost))
	korzen.AssemblyLinearVelocity = Vector3.zero
	korzen.AssemblyAngularVelocity = Vector3.zero
	kontener:SetAttribute("Skokow", (kontener:GetAttribute("Skokow") or 0) + 1)
	kontener:SetAttribute("OstatniSkok", krok)
	return { ok = true }
end

local zdarzenie -- (gracz, nazwa) — niżej

------------------------------------------------------------------ przygotowania kroków (nazwane w D.etapy[krok].przygotuj)
local PRZYGOTUJ = {}

-- czy broń była w ręku przed wykuciem — wyskok „WEAPON EQUIPPED!” tylko, gdy założyła ją kuźnia
local function bronPrzedKowalem(gracz, w)
	local s = kuznia("stan", gracz)
	w.bronPrzed = type(s) == "table" and s.ok == true and s.bronWReku == true
end

-- kowal: składnik pierwszej krainy do D.kuznia.ile_skladnika i token krainy (kucie go wymaga) — kuźnia "dar", raz na
-- profil (w.st.dary.skladniki; kuźnia sama pilnuje też „raz na sesję” i atrybutu PoradnikTrwa)
function PRZYGOTUJ.skladniki(gracz, w)
	if not w then
		return false
	end
	bronPrzedKowalem(gracz, w)
	-- po wygranej ze slime'em dar idzie z opóźnieniem (najpierw łup z walki) i z wyskokiem „+6” — wejście w krok
	-- kowala (przygotowanie) go nie uprzedza; przygotowanie kowala daje dar tylko po ponownym wejściu
	if w.st.dary.skladniki or w.skladnikiPoWalce then
		return false
	end
	local K = D.kuznia
	local r = kuznia("dar", gracz, { skladnik = K.skladnik, ile = K.ile_skladnika, kraina = K.kraina })
	if type(r) == "table" and (r.ok == true or r.powod == "juz") then
		w.st.dary.skladniki = true
		zapiszProfil(gracz, w)
		kontener:SetAttribute("OstatniDarKuzni", string.format("+%s, token %s", tostring(r.dodano or 0), tostring(r.token)))
		return true
	end
	warn(P .. "dar kuźni nie wszedł: " .. tostring(type(r) == "table" and r.powod or r))
	return false
end

-- ulepszenie: bez wykutego przedmiotu nie ma czego ulepszać — krok przechodzi sam
function PRZYGOTUJ.przedmiot_kuzni(gracz)
	local s = kuznia("stan", gracz)
	if type(s) == "table" and s.ok == true and s.egzemplarzy == 0 then
		task.defer(zdarzenie, gracz, "pominiety")
	end
	-- koło ocen kuźni sprawdza Rybki na rolkę PRZED bonem (plik kuźni, nie zmieniamy) — zapisujemy, gdy gracz ich nie ma
	local DK = modul(workspace:FindFirstChild(D.kuznia.kontener), "DaneKuzni")
	local rolka = DK and DK.oceny and DK.oceny.kosztRolki and DK.oceny.kosztRolki[D.kuznia.kraina]
	local zloto = gracz:GetAttribute(SG.zloto)
	if type(zloto) == "number" and type(rolka) == "number" and zloto < rolka then
		kontener:SetAttribute("UwagaUlepszenia", string.format("za mało Rybek na sprawdzenie koła: %d < %d", zloto, rolka))
	end
end

-- mag: bez broni do zaklęcia (tarcze i zbroje zaklęć nie biorą) krok przechodzi sam; od D-280 kuźnia daje broń przy
-- pierwszym wykuciu, więc to tylko zabezpieczenie (np. gracz wykuł z zakładki ARMOR)
function PRZYGOTUJ.bron_maga(gracz)
	local s = kuznia("stan", gracz)
	if type(s) ~= "table" or s.ok ~= true then
		return -- nie wiadomo — krok zostaje (lepiej czekać niż pominąć)
	end
	if s.bronDoZaklecia ~= true then
		task.defer(zdarzenie, gracz, "pominiety")
	end
end

------------------------------------------------------------------ haczyki po końcu kroku (nazwane w D.etapy[krok].potem)
local PO = {}

-- pierwsze wykucie daje broń klasy (Karol 14.12: „pierwszy item po pierwszym forge'u… pierwszą broń tylko”) — od D-280
-- robi to sama kuźnia dla każdego gracza bez broni w ręku (slot broni, broń założona); tu tylko wyskok
function PO.pierwsza_bron(gracz, w)
	task.wait(0.4) -- wejście w następny krok (bon ulepszenia) najpierw
	local s = kuznia("stan", gracz)
	if type(s) ~= "table" or s.ok ~= true or s.bronWReku ~= true or w.bronPrzed then
		return
	end
	kontener:SetAttribute("PierwszaBron", "pierwsza_bron")
	if gracz.Parent == Players then
		zdarzenia:FireClient(gracz, "rada", "pierwsza_bron")
	end
end

-- dar Diamentów dokładnie na pierwszy węzeł drzewka (raz na przebieg poradnika): nagroda stanu gracza ze źródła Poradnik
local function darGemow(gracz, w)
	if w.st.dary.gemy then
		return
	end
	local DT = modul(RS:FindFirstChild("Shared"), D.drzewko.dane)
	local koszt = DT and DT[D.drzewko.koszt]
	if type(koszt) ~= "number" or koszt < 1 then
		return
	end
	w.st.dary.gemy = true
	zapiszProfil(gracz, w)
	local lup = { zloto = 0, doswiadczenie = 0, tokeny_krainy = 0, gemy = math.floor(koszt), shard_ewolucji = 0, kraina = "" }
	local r = wolaj(sygnal(SG.kontener, SG.sterowanie), "nagroda", gracz, lup, SG.zrodlo_daru)
	if type(r) ~= "table" or r.ok ~= true then
		warn(P .. "dar Diamentów nie wszedł: " .. tostring(type(r) == "table" and r.powod or r))
	end
end

-- wejście w krok: bon, dar, przygotowanie, wartość „przed” dla warunków rosnie / zmiana
local function wejscie(gracz, w)
	local krok = w.st.krok
	local e = D.etapy[krok] or {}
	ustawBon(gracz, krok)
	if e.dar == "gemy_wezla" then
		darGemow(gracz, w)
	end
	if e.przygotuj and PRZYGOTUJ[e.przygotuj] then
		local ok, blad = pcall(PRZYGOTUJ[e.przygotuj], gracz, w)
		if not ok then
			warn(P .. "przygotowanie " .. e.przygotuj .. ": " .. tostring(blad))
		end
	end
	local k = e.koniec
	if k and (k.rodzaj == "atrybut_gracza_rosnie" or k.rodzaj == "atrybut_gracza_zmiana") then
		w.przed = gracz:GetAttribute(k.atrybut)
	elseif k and k.rodzaj == "pakiet" then
		w.przed = L.podpisPakietu(wolaj(sygnal(SG.kontener, SG.dane), "czytaj", gracz, k.pakiet), k.pola)
	end
end

local function ustawKrok(gracz, w, nowy)
	local stary = w.st.krok
	w.st.krok = nowy
	w.skoki[nowy] = nil
	if nowy == D.kroki[#D.kroki] then
		w.st.koniec = true
	end
	gracz:SetAttribute(A.krok, nowy)
	zapiszProfil(gracz, w)
	local stare = D.etapy[stary]
	if stare and stare.rada then
		zdarzenia:FireClient(gracz, "rada", stare.rada)
	end
	if stare and stare.potem and PO[stare.potem] then
		task.spawn(function()
			local ok, blad = pcall(PO[stare.potem], gracz, w)
			if not ok then
				warn(P .. "haczyk po kroku " .. stare.potem .. ": " .. tostring(blad))
			end
		end)
	end
	if w.st.koniec then
		w.aktywny = false
		wolaj(sygnal(SG.kontener, SG.sterowanie), "bon", gracz, nil)
		gracz:SetAttribute(A.trwa, false)
		zdarzenia:FireClient(gracz, "koniec", { pominiety = false })
		kontener:SetAttribute("Ukonczonych", (kontener:GetAttribute("Ukonczonych") or 0) + 1)
		return
	end
	wejscie(gracz, w)
	wyslij(gracz, w)
end

zdarzenie = function(gracz, nazwa)
	local w = stany[gracz]
	if not w or not w.aktywny then
		return
	end
	local n = L.nastepny(D, w.st.krok, nazwa)
	if n ~= w.st.krok then
		kontener:SetAttribute("OstatnieZdarzenie", w.st.krok .. " → " .. n .. " (" .. tostring(nazwa) .. ")")
		ustawKrok(gracz, w, n)
	end
end

------------------------------------------------------------------ warunki końca: jedno podłączenie na źródło
local function warunek(gracz)
	local w = stany[gracz]
	local e = w and w.aktywny and D.etapy[w.st.krok]
	return w, e and e.koniec
end

-- atrybuty gracza (wszystkie rodzaje „atrybut_gracza*” z danych) — podłączane raz na start poradnika (stare rozłączane)
local polaczenia = {} -- [gracz] = { RBXScriptConnection }
local function rozlacz(gracz)
	for _, c in polaczenia[gracz] or {} do
		c:Disconnect()
	end
	polaczenia[gracz] = nil
end

local function sluchajGracza(gracz)
	rozlacz(gracz)
	local lista = {}
	polaczenia[gracz] = lista
	local atrybuty = {}
	for _, e in D.etapy do
		local k = e.koniec
		if k and k.atrybut and string.sub(k.rodzaj, 1, 14) == "atrybut_gracza" then
			atrybuty[k.atrybut] = true
		end
	end
	local poprzednie = {} -- ostatnia wartość atrybutu (warunek „bez_nil”)
	for atr in atrybuty do
		poprzednie[atr] = gracz:GetAttribute(atr)
		table.insert(lista, gracz:GetAttributeChangedSignal(atr):Connect(function()
			local v = gracz:GetAttribute(atr)
			local stara = poprzednie[atr]
			poprzednie[atr] = v
			local w, k = warunek(gracz)
			if not (k and k.atrybut == atr) then
				return
			end
			if (k.rodzaj == "atrybut_gracza" and v == true)
				or (k.rodzaj == "atrybut_gracza_rosnie" and type(v) == "number" and v > (tonumber(w.przed) or 0))
				or (k.rodzaj == "atrybut_gracza_zmiana" and L.koniecZmiany(k, w.przed, stara, v)) then
				zdarzenie(gracz, k.zdarzenie)
			end
		end))
	end
end

local podlaczone = {}
local function podlaczKontenery()
	for _, e in D.etapy do
		local k = e.koniec
		if k and k.rodzaj == "atrybut_kontenera" then
			local c = workspace:FindFirstChild(k.kontener)
			local klucz = k.kontener .. "/" .. k.atrybut
			if c and podlaczone[klucz] ~= c then
				podlaczone[klucz] = c
				c:GetAttributeChangedSignal(k.atrybut):Connect(function()
					local v = c:GetAttribute(k.atrybut)
					for g in stany do
						local _, kw = warunek(g)
						if kw and kw.rodzaj == "atrybut_kontenera" and kw.kontener == k.kontener and kw.atrybut == k.atrybut then
							local r = L.koniecZAtrybutu(kw, v, g.Name)
							if r == "koniec" then
								zdarzenie(g, kw.zdarzenie)
							elseif r == "ponow" then
								ustawBon(g, stany[g].st.krok) -- pudło koła: następna próba też darmowa
							end
						end
					end
				end)
			end
		end
	end
	-- walka: wygrana z gatunkiem kroku „walka”
	local k = workspace:FindFirstChild(D.walka.kontener)
	local s = k and k:FindFirstChild("Sygnaly")
	local ev = s and s:FindFirstChild(D.walka.sygnal)
	if ev and ev:IsA("BindableEvent") and podlaczone.walka ~= ev then
		podlaczone.walka = ev
		ev.Event:Connect(function(gracz, info)
			local w, kw = warunek(gracz)
			if kw and kw.rodzaj == "walka" and L.wygranaSlime(D, info) then
				local e = D.etapy[w.st.krok]
				if e.po == "skladniki" then
					w.skladnikiPoWalce = true
					task.spawn(function()
						task.wait(D.kuznia.dolozenie_po_s) -- najpierw zwykły łup kuźni z tej walki
						local wt = stany[gracz]
						if wt then
							wt.skladnikiPoWalce = nil
						end
						local dano = PRZYGOTUJ.skladniki(gracz, wt)
						if dano and gracz.Parent == Players then
							zdarzenia:FireClient(gracz, "nagroda", { ile = D.kuznia.ile_skladnika })
						end
					end)
				end
				zdarzenie(gracz, kw.zdarzenie)
			end
		end)
	end
end

------------------------------------------------------------------ start poradnika dla gracza
-- wygrane walki z profilu stanu gracza (SterowanieSerwera "stan" — haczyk gry, zostaje w wydaniu); nil = nie wiadomo
local function wygraneGracza(gracz)
	local r = wolaj(sygnal(SG.kontener, SG.sterowanie), "stan", gracz)
	local wk = type(r) == "table" and r.walki
	return if type(wk) == "table" and type(wk.wygrane) == "number" then wk.wygrane else nil
end

local function aktywuj(gracz, wymus)
	local kSG = workspace:FindFirstChild(SG.kontener)
	local info = {
		studio = game:GetService("RunService"):IsStudio(), user_id = gracz.UserId, dla = kontener:GetAttribute(A.konto),
		proba_do = kSG and kSG:GetAttribute(SG.proba_do), teraz = os.time(),
		w_probie = kontener:GetAttribute(A.w_probie) == true, od_nowa = kontener:GetAttribute(A.od_nowa) == true,
	}
	if wymus then
		-- haczyk prób „start”: od zera, mimo znacznika próby
		info.dla, info.proba_do, info.od_nowa = gracz.UserId, nil, true
	end
	-- przed profilem: tylko znacznik próby i „od nowa” (konto Karola w Studio)
	local r = L.czyUruchomic(D, info)
	if not r[1] then
		kontener:SetAttribute("OstatniaOdmowa", r[2])
		return
	end
	local odZera = r[2] == "od_nowa"
	if odZera then
		gracz:SetAttribute(A.brama_od_nowa, true) -- przed wczytaniem profilu: serwer bramy zacznie od zamkniętej bramy
	end
	if not czekajNaProfil(gracz) then
		return
	end
	local wpis = if odZera then nil else czytajProfil(gracz)
	local st = L.zProfilu(D, wpis)
	info.koniec, info.pominiety, info.nowy = st.koniec, st.pominiety, wpis == nil
	if info.nowy and not odZera then
		-- D-280: gracz z postępem bez wpisu poradnika (grał przed wydaniem poradnika) — bez poradnika
		local poz = gracz:GetAttribute(D.weteran.atrybut_poziomu)
		info.poziom = if type(poz) == "number" then poz else nil
		if not (info.poziom and info.poziom > D.weteran.poziom_maks) then
			info.wygrane = wygraneGracza(gracz)
		end
	end
	r = L.czyUruchomic(D, info)
	if not r[1] then
		kontener:SetAttribute("OstatniaOdmowa", r[2])
		return
	end
	if gracz.Parent ~= Players then
		return
	end
	local w = { st = st, aktywny = true, odNowa = odZera, ostatnie = 0, skoki = {}, skokTrwa = false, wejscie = true }
	stany[gracz] = w
	gracz:SetAttribute(A.trwa, true)
	gracz:SetAttribute(A.krok, st.krok)
	-- stan bramy musi być znany, zanim krok „krol” sprawdzi, czy brama jest już otwarta
	local t0 = os.clock()
	while gracz.Parent == Players and gracz:GetAttribute(D.brama.gotowa) ~= true and os.clock() - t0 < 20 do
		task.wait(0.2)
	end
	sluchajGracza(gracz)
	zapiszProfil(gracz, w)
	wejscie(gracz, w)
	wyslij(gracz, w)
	local k = (D.etapy[st.krok] or {}).koniec
	if k and k.rodzaj == "atrybut_gracza" and gracz:GetAttribute(k.atrybut) == true then
		zdarzenie(gracz, k.zdarzenie)
	end
	kontener:SetAttribute("Aktywnych", (kontener:GetAttribute("Aktywnych") or 0) + 1)
	kontener:SetAttribute("OstatniStart", (if wpis == nil then "nowy:" else "z profilu:") .. st.krok)
end

-- SKIP TUTORIAL (D-280, Karol 15.12): koniec poradnika na życzenie gracza — gracz zostaje z tym, co ma; profil
-- { koniec, pominiety } — poradnik już nie wraca
local function pominPoradnik(gracz, w)
	if not w.aktywny then
		return
	end
	local krok = w.st.krok
	w.st = L.pomin(D, w.st)
	w.aktywny = false
	gracz:SetAttribute(A.krok, w.st.krok)
	zapiszProfil(gracz, w)
	wolaj(sygnal(SG.kontener, SG.sterowanie), "bon", gracz, nil)
	gracz:SetAttribute(A.trwa, false)
	zdarzenia:FireClient(gracz, "koniec", { pominiety = true })
	kontener:SetAttribute("Pominietych", (kontener:GetAttribute("Pominietych") or 0) + 1)
	kontener:SetAttribute("OstatniePominiecie", krok)
end

Players.PlayerAdded:Connect(function(g)
	task.spawn(aktywuj, g)
end)
for _, g in Players:GetPlayers() do
	task.spawn(aktywuj, g)
end
Players.PlayerRemoving:Connect(function(g)
	stany[g] = nil
	rozlacz(g)
end)

zdarzenia.OnServerEvent:Connect(function(gracz, rodzaj, arg)
	local w = stany[gracz]
	if not w or not w.aktywny then
		return
	end
	if rodzaj == "skok" then
		-- osobno od limitu zdarzeń: raz na wejście w krok (w.skoki) i nie dwa naraz
		if w.skokTrwa then
			return
		end
		w.skokTrwa = true
		local krok = w.st.krok
		local ok, r = pcall(przenies, gracz, w, arg)
		w.skokTrwa = false
		if not ok then
			warn(P .. "przeniesienie: " .. tostring(r))
			r = { ok = false, powod = "blad" }
		end
		r.krok = krok
		if gracz.Parent == Players then
			zdarzenia:FireClient(gracz, "skok", r)
		end
		return
	end
	local t = os.clock()
	if t - w.ostatnie < D.czasy.odstep_zdarzen_s then
		return
	end
	w.ostatnie = t
	local k = (D.etapy[w.st.krok] or {}).koniec
	if rodzaj == "gotowy" then
		wyslij(gracz, w)
	elseif rodzaj == "pomin" then
		pominPoradnik(gracz, w)
	elseif k and k.rodzaj == "klient" and rodzaj == k.zdarzenie then
		zdarzenie(gracz, rodzaj)
	end
end)

-- pętla: podłączenia (kontenery mogą dojść później) i odnowienie bonu przed wygaśnięciem
task.spawn(function()
	while kontener.Parent do
		podlaczKontenery()
		for g, w in stany do
			local k = (D.etapy[w.st.krok] or {}).koniec
			-- krok z „ponow” (koło ocen): bon odnawiany co chwilę — pudło niczego nie kosztuje, także gdy dwa pudła z rzędu
			-- dają ten sam napis atrybutu (wtedy atrybut się nie zmienia i słuchacz nie dostaje zdarzenia)
			local odnow = if k and k.ponow then 1.5 else D.bon_s / 2
			if w.aktywny and g.Parent == Players and L.bon(D, w.st.krok) and not w.bezOdnowy
				and os.clock() - (w.bonCzas or 0) > odnow then
				ustawBon(g, w.st.krok)
			end
			-- warunek „pakiet” (questy): podpis pól pakietu profilu inny niż przy wejściu w krok
			if w.aktywny and g.Parent == Players and k and k.rodzaj == "pakiet" then
				local teraz = L.podpisPakietu(wolaj(sygnal(SG.kontener, SG.dane), "czytaj", g, k.pakiet), k.pola)
				if w.przed ~= nil and teraz ~= w.przed then
					zdarzenie(g, k.zdarzenie)
				end
			end
		end
		task.wait(D.czasy.petla_serwera_s)
	end
end)

------------------------------------------------------------------ haczyk testowy
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
sterowanie.OnInvoke = function(polecenie, g, a)
	local gracz = if typeof(g) == "Instance" and g:IsA("Player") then g else Players:GetPlayers()[1]
	if not gracz then
		return { ok = false, powod = "brak_gracza" }
	end
	local w = stany[gracz]
	if polecenie == "stan" then
		return { ok = true, aktywny = w ~= nil and w.aktywny, krok = w and w.st.krok, koniec = w and w.st.koniec,
			odNowa = w and w.odNowa, odmowa = kontener:GetAttribute("OstatniaOdmowa"), profil = czytajProfil(gracz),
			pominiety = w and w.st.pominiety, dary = w and w.st.dary }
	elseif polecenie == "zdarzenie" then
		zdarzenie(gracz, a)
		return { ok = true, krok = w and w.st.krok }
	elseif polecenie == "krok" then
		if not w or type(a) ~= "string" or not table.find(D.kroki, a) then
			return { ok = false, powod = "zly_krok" }
		end
		w.aktywny = true
		w.st.koniec = false
		ustawKrok(gracz, w, a)
		return { ok = true, krok = w.st.krok }
	elseif polecenie == "start" then
		if w then
			w.aktywny = false
		end
		stany[gracz] = nil
		task.spawn(aktywuj, gracz, true)
		return { ok = true }
	elseif polecenie == "ponownie" then
		-- jak ponowne wejście gracza: pamięć serwera od zera, krok i dary z profilu (bez „od nowa”)
		if w then
			w.aktywny = false
		end
		stany[gracz] = nil
		local poprzednie = kontener:GetAttribute(A.od_nowa)
		kontener:SetAttribute(A.od_nowa, false)
		task.spawn(function()
			aktywuj(gracz)
			kontener:SetAttribute(A.od_nowa, poprzednie)
		end)
		return { ok = true }
	elseif polecenie == "pomin" then
		if not w then
			return { ok = false, powod = "brak" }
		end
		pominPoradnik(gracz, w)
		return { ok = true, krok = w.st.krok, profil = czytajProfil(gracz) }
	end
	return { ok = false, powod = "nieznane" }
end
-- @/proby

kontener:SetAttribute(A.gotowy, true)
