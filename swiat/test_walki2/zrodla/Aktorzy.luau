--[[
	Aktorzy — lokalne klony aktorów walki v2 (klasy gracza i przeciwnicy) z własnymi klipami i obrysem.

	Szablony stoją w Workspace/TestWalki2/Aktorzy/<klucz> (galeria na północ od podestu; buduje je zbuduj.py
	z dane/<klucz>.json). Klient klonuje szablon LOKALNIE (inni gracze go nie widzą), ustawia w scenie i gra klipy
	z danych (moduł Klipy). Tabela aktorów (Moduly/TabelaAktorow) powstaje z swiat/test_walki2/aktorzy.py.

	API (klucz = id klasy albo przeciwnika z silnika: wojownik, zwiadowca, mag, lesny_slime, cierniowy_wilk,
	muchomornik, lesny_troll, straznik_lasu):
		Aktorzy.kolejnosc                 lista kluczy w kolejności tabeli
		Aktorzy.wpis(klucz)               wiersz tabeli (pola opisane w aktorzy.py; wymiary w studach)
		Aktorzy.klip(klucz, akcja, rodzaj?)  nazwa klipu dla akcji albo id umiejętności; nil = brak klipu (ruch
		                                  proceduralny); rodzaj = rodzaj broni w łapie (D-222: wpis.klipyBroni[rodzaj])
		Aktorzy.rodzajBroni(klucz, model) → rodzaj broni, którą aktor trzyma (atrybut BronKowala → TabelaAktorow
		                                  .rodzajeBroni, bez broni od kowala — broń startowa klasy .bronStartowa)
		Aktorzy.nowy(klucz, cfZiemi, opcje?) → aktor
			cfZiemi: CFrame punktu na ziemi pod aktorem, LookVector = przód (np. Ustawienia.miejsce("gracz"))
			opcje.rodzic  gdzie wstawić klon (domyślnie kontener; walka: własny folder sceny)
			opcje.obrys   "brak" | "highlight" | "skorupa" (domyślnie Ustawienia.OBRYS)
			opcje.reczny  true → Klipy liczone ręcznie (aktor.klipy:krok(dt) i :zastosuj())
			opcje.bezSpoczynku  true → nie włączaj od razu klipu spoczynku
			opcje.stroj   (D-071, swiat/stroje_proba) bohater w stroju: tabela id przedmiotów | false = dawny szablon |
			              nil = strój lokalnego gracza z atrybutu serwera; bez kontenera Workspace/StrojeProba, bez
			              stroju u gracza albo przy błędzie — dawny szablon (pełny strój), jak przed tą zmianą
			opcje.rasa    (29.11.2026) bohater w wyglądzie rasy jak w świecie: id rasy („DarkElf”) | false = bez rasy |
			              nil = rasa lokalnego gracza (atrybut Race); tylko klasy (rola „klasa”) o szkielecie wzoru rasy
			              (od 1.12.2026 wszystkie trzy: Mag, Wojownik i Zwiadowca to koty, D-207) — opis przy zRasa
		Aktorzy.model(klucz, opcje?) → Model   sam model aktora (strój, rasa), bez rodzica, klipów i obrysu (testy)
		Aktorzy.tenSamSzkielet(model, wzor) → boolean   czy kości i stawy aktora są takie jak we wzorze rasy
	aktor:
		aktor.klucz, aktor.wpis, aktor.model, aktor.hrp, aktor.klipy (odtwarzacz z modułu Klipy),
		aktor.rodzajBroni (D-222: „miecz”, „topor”, „mlot”, „dzida”, „sztylet”, „proca”, „luk”, „kostur” albo nil;
		  też atrybut modelu RodzajBroni) — maKlip, graj, chwila i punkt biorą najpierw klip i punkt tego rodzaju,
		aktor.liczbaCzesci (widoczne bryły, bez skorupy), aktor.liczbaInstancji
		aktor:graj(akcja, opcjeKlipu?) → tor | nil   akcja = AKCJE z tabeli albo id umiejętności; nil = brak klipu.
			opcjeKlipu jak Klipy:graj, plus opcjeKlipu.naTrafieniu = fn(tor) — wołane w chwili trafienia z tabeli
			(wpis.chwile[klip]); gdy dla klipu nie ma chwili, w połowie klipu
		aktor:spoczynek(przejscie?)        zapętlony klip spoczynku
		aktor:maKlip(akcja) → nazwa | nil   aktor:chwila(akcja) → s | nil (chwila trafienia przy prędkości 1)
		aktor:ustaw(cfZiemi)               przestaw całego aktora (ruch proceduralny: doskok, odrzut, upadek całego ciała)
		aktor:cfZiemi() → CFrame
		aktor:punkt(nazwa) → CFrame | nil   świat: "Bron", "Pocisk", "Piers" (+ "Tarcza" u Wojownika), "Pasek" (nad głową)
		aktor:obrys(tryb)                  zmień obrys w trakcie
		aktor:przezroczystosc(x)           LocalTransparencyModifier wszystkich brył (0 = widać, 1 = schowany)
		aktor:zniszcz()
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local moduly = script.Parent
local kontener = moduly.Parent
local Ustawienia = require(moduly:WaitForChild("Ustawienia"))
local Klipy = require(moduly:WaitForChild("Klipy"))
local Tabela = require(moduly:WaitForChild("TabelaAktorow"))
local CieciwaLuku = require(moduly:WaitForChild("CieciwaLuku")) -- cięciwa łuku naciągana łapą (3.12.2026)
local folderDanych = moduly:WaitForChild("DaneAktorow")

local Aktorzy = {}
Aktorzy.kolejnosc = Tabela.kolejnosc
Aktorzy.AKCJE = Tabela.akcje
local Aktor = {}
Aktor.__index = Aktor

local daneKlipow: { [string]: any } = {}

function Aktorzy.wpis(klucz: string)
	return Tabela.aktorzy[klucz]
end

function Aktorzy.klip(klucz: string, akcja: string, rodzaj: string?): string?
	local w = Tabela.aktorzy[klucz]
	if not w then
		return nil
	end
	-- D-222: klip według rodzaju broni w łapie (cięcie mieczem, rąbnięcie toporem, strzał z procy i z łuku…)
	local kb = rodzaj and w.klipyBroni and w.klipyBroni[rodzaj]
	if kb and type(kb[akcja]) == "string" then
		return kb[akcja]
	end
	local k = w.klipy[akcja]
	if k == nil then
		k = w.umiejetnosci[akcja]
	end
	return if type(k) == "string" then k else nil
end

local function dane(klucz: string)
	local d = daneKlipow[klucz]
	if not d then
		local modul = folderDanych:WaitForChild(klucz, 5)
		if not modul then
			error("Aktorzy: brak danych klipów aktora " .. klucz)
		end
		d = require(modul)
		daneKlipow[klucz] = d
	end
	return d
end

local function szablon(klucz: string): Model
	local folder = kontener:WaitForChild("Aktorzy", 5)
	local m = folder and folder:WaitForChild(klucz, 5)
	if not m then
		error("Aktorzy: brak szablonu aktora " .. klucz .. " w " .. kontener:GetFullName() .. ".Aktorzy")
	end
	return m :: Model
end

-- strój bohatera (D-071, próba swiat/stroje_proba): moduł Workspace/StrojeProba/Moduly/Ubieranie składa aktora z gołego
-- ciała i przedmiotów założonych przez gracza (strój decyduje serwer przymierzalni) na szkielecie tego szablonu;
-- nil = dawny szablon (brak kontenera, klasa bez danych, brak stroju, błąd)
local function modulUbierania(): any?
	local sp = workspace:FindFirstChild("StrojeProba")
	local moduly = sp and sp:GetAttribute("Wygenerowane") == true and sp:FindFirstChild("Moduly")
	local m = moduly and moduly:FindFirstChild("Ubieranie")
	if not m or not m:IsA("ModuleScript") then
		return nil
	end
	local ok, U = pcall(require, m)
	if not ok then
		warn("[StrojeProba] moduł Ubieranie: " .. tostring(U))
		return nil
	end
	return if type(U) == "table" and type(U.dlaAktora) == "function" then U else nil
end

-- (D-207, 1.12.2026) szablon walki tej klasy jest kotem (kość Tail), a dane strojów próby mają dla niej ludzkie ciało
-- (Rycerz, Zwiadowca): Ubieranie złożyłoby ludzkie bryły na kocim szkielecie — broń od kowala daje bronKowalaKota
local function kotBezDanychKota(U: any, klucz: string, wzor: Model): boolean
	local K = U and U.D and U.D.klasy and U.D.klasy[klucz]
	return wzor:FindFirstChild("Tail") ~= nil and K ~= nil and K.cialo ~= "kot"
end

-- kto: gracz, którego strój pokazujemy (Paweł 1.01.2027, pojedynki: przeciwnikiem jest drugi gracz); nil = gracz lokalny
local function zeStrojem(klucz: string, wzor: Model, stroj: any, kto: Player?): Model?
	if stroj == false then
		return nil
	end
	local U = modulUbierania()
	if not U or kotBezDanychKota(U, klucz, wzor) then
		return nil
	end
	if kto and stroj == nil then
		stroj = (U.strojWidoczny or U.strojGracza)(kto, klucz)
		if stroj == nil then
			return nil
		end
	end
	local ok, wynik = pcall(U.dlaAktora, klucz, wzor, stroj)
	if not ok then
		warn("[StrojeProba] aktor " .. klucz .. " bez stroju (dawny szablon): " .. tostring(wynik))
		return nil
	end
	return wynik
end

------------------------------------------------------------------ rasa gracza (29.11.2026)
--[[ Karol 29.11: „w walce nie pokazuje się skin, którym gram” — po świecie chodził Mrocznym elfem, a w walce był rudy
	Kot-Mag w turkusowej szacie. Po świecie gracz z rasą chodzi kotem swojej rasy: klient Pawła
	(src/client/KotRasySwiatClient) klonuje u siebie wzór ReplicatedStorage.KotyRasSwiat.Race_<Race> (atrybut gracza Race,
	wyłącznik: atrybut Wlaczone folderu) i dokłada broń klasy. Wzory mają TEN SAM szkielet co Kot-Mag z walki (te same
	kości, rozmiary i stawy C0/C1 — sprawdzone w Studio 29.11), a ich bryły są przyspawane do części kości.
	Dlatego bryły wzoru rasy przenosimy na szkielet aktora walki: każda w tym samym miejscu względem swojej kości, spaw
	Weld z jawnym C0 (jak w Ubieranie), więc klipy walki (Motor6D.Transform kości aktora) działają bez zmian. Z aktora
	zostają szkielet, zaczepy i punkty Punkt_*; kapelusz, szata i reszta stroju klasy znikają, bo w świecie kot rasy
	też ich nie nosi. Broń jak w świecie (klient Pawła, dajBron): broń od kowala (grupa Bron_* z Ubieranie, atrybut
	StrojProba_<klasa>), a bez niej broń startowa klasy WyborKlasyModele.Weapon_<Klasa>_Kot (bronStartowa); gdy jej
	nie ma — broń szablonu walki.
	Tylko gdy szkielet wzoru zgadza się ze szkieletem aktora. Od 1.12.2026 (D-207, „tylko koty”) Wojownik i Zwiadowca
	walczą kotem na tym samym szkielecie (swiat/postacie/kot_wojownik.py, kot_zwiadowca.py; szablon z kijem / procą
	startową), więc działa to dla wszystkich trzech klas. Pliki Pawła tylko czytamy (wzory ras). ]]
local TRZYMANE = { StaffPivot = true, RightHand = true, LeftHand = true } -- kości broni i drugiej ręki
local TOLERANCJA_STAWU = 0.01

local function wzorRasy(rasa: any): Model?
	if typeof(rasa) ~= "string" or rasa == "" then
		return nil
	end
	local f = game:GetService("ReplicatedStorage"):FindFirstChild("KotyRasSwiat")
	if not f or f:GetAttribute("Wlaczone") == false then
		return nil -- podgląd kotów ras wyłączony: w świecie chodzi bohater klasy, więc i w walce dawny wygląd
	end
	local m = f:FindFirstChild("Race_" .. rasa)
	return if m and m:IsA("Model") then m else nil
end

-- kości modelu: bezpośrednie dzieci-bryły ze stawem Motor6D (jak wymaga moduł Klipy) → staw
local function stawy(model: Model): { [string]: Motor6D }
	local t = {}
	for _, c in model:GetChildren() do
		if c:IsA("BasePart") then
			local m = c:FindFirstChildOfClass("Motor6D")
			if m then
				t[c.Name] = m
			end
		end
	end
	return t
end

local function blisko(a: CFrame, b: CFrame): boolean
	return (a.Position - b.Position).Magnitude <= TOLERANCJA_STAWU and a.XVector:Dot(b.XVector) > 0.9995
		and a.YVector:Dot(b.YVector) > 0.9995
end

-- czy każda kość aktora ma we wzorze rasy kość o tej samej nazwie, tym samym stawie, rodzicu i C0/C1
function Aktorzy.tenSamSzkielet(aktor: Model, wzor: Model): boolean
	local sa, sw = stawy(aktor), stawy(wzor)
	local n = 0
	for nazwa, m in sa do
		local o = sw[nazwa]
		if not o or o.Name ~= m.Name or not (o.Part0 and m.Part0) or o.Part0.Name ~= m.Part0.Name
			or not blisko(o.C0, m.C0) or not blisko(o.C1, m.C1) then
			return false
		end
		n += 1
	end
	return n > 0
end

local function spaw(w: Instance): boolean
	return w:IsA("WeldConstraint") or (w:IsA("JointInstance") and not w:IsA("Motor6D"))
end

-- kość broni / dłoni, do której spawana jest grupa (Model); nil = grupa nie jest trzymana w łapach
local function koscTrzymana(g: Model, kosci: { [string]: BasePart }): BasePart?
	for _, w in g:GetDescendants() do
		if spaw(w) then
			for _, p in { (w :: any).Part0, (w :: any).Part1 } do
				if p and TRZYMANE[p.Name] and kosci[p.Name] == p then
					return p
				end
			end
		end
	end
	return nil
end

-- grupa (Model) trzymana w łapach: broń z kowala (Bron_*) albo spawana do kości broni / dłoni
local function trzymana(g: Model, kosci: { [string]: BasePart }): boolean
	return string.sub(g.Name, 1, 5) == "Bron_" or koscTrzymana(g, kosci) ~= nil
end

local function koscPoNazwie(model: Model): { [string]: BasePart }
	local t = {}
	for _, c in model:GetChildren() do
		if c:IsA("BasePart") then
			t[c.Name] = c
		end
	end
	return t
end

--[[ Przenosi widoczne bryły z modelu `zrodlo` na kości modelu `cel` (te same nazwy kości): bryła trafia w to samo
	miejsce względem swojej kości (kość = partner spawu, także przez łańcuch spawów, inaczej rodzic), z własnym spawem
	Weld (C0). `wybierz(bryla)` → false pomija bryłę, (true, rodzic) bierze ją (rodzic nil = kość celu). Zwraca liczbę
	przeniesionych brył. ]]
local function przenies(zrodlo: Model, cel: Model, wybierz: (BasePart) -> (boolean, Instance?), nazwaSpawu: string): number
	local koscZ = {}
	for _, c in zrodlo:GetChildren() do
		if c:IsA("BasePart") then
			koscZ[c] = true
		end
	end
	local koscC = koscPoNazwie(cel)
	-- kość każdej bryły: spaw z kością wprost albo przez łańcuch spawów bryła–bryła (np. kostur szablonu)
	local doKosci, pary = {}, {}
	for _, w in zrodlo:GetDescendants() do
		if spaw(w) then
			local a, b = (w :: any).Part0, (w :: any).Part1
			if a and b then
				if koscZ[a] and not koscZ[b] then
					doKosci[b] = a
				elseif koscZ[b] and not koscZ[a] then
					doKosci[a] = b
				elseif not koscZ[a] and not koscZ[b] then
					table.insert(pary, { a, b })
				end
			end
		end
	end
	local zmiana = #pary > 0
	while zmiana do
		zmiana = false
		for _, para in pary do
			local a, b = para[1], para[2]
			if doKosci[a] and not doKosci[b] then
				doKosci[b], zmiana = doKosci[a], true
			elseif doKosci[b] and not doKosci[a] then
				doKosci[a], zmiana = doKosci[b], true
			end
		end
	end
	local n = 0
	for _, d in zrodlo:GetDescendants() do
		if not d:IsA("BasePart") or koscZ[d] or d.Transparency >= 1 then
			continue
		end
		local bierz, rodzic = wybierz(d)
		if not bierz then
			continue
		end
		local kz = doKosci[d] or (if d.Parent and koscZ[d.Parent] then d.Parent else nil)
		local kc = kz and koscC[kz.Name]
		if not kc then
			continue
		end
		local lok = kz.CFrame:ToObjectSpace(d.CFrame)
		local p = d:Clone()
		for _, x in p:GetChildren() do
			if spaw(x) or x:IsA("BasePart") or x:IsA("LuaSourceContainer") then
				x:Destroy() -- spawy wzoru wskazują jego kości; bryły-dzieci przenosimy osobno
			end
		end
		p.Anchored = false
		p.CanCollide, p.CanTouch, p.CanQuery, p.Massless = false, false, false, true
		p.CFrame = kc.CFrame * lok
		local w = Instance.new("Weld")
		w.Name = nazwaSpawu
		w.Part0 = kc
		w.Part1 = p
		w.C0 = lok
		w.Parent = p
		p.Parent = rodzic or kc
		n += 1
	end
	return n
end

-- grupy trzymane szablonu (broń klasy) w modelu `cel` — gdy nie ma broni od kowala ani modelu broni startowej
local function bronSzablonu(wzor: Model, cel: Model): number
	local kosciW = koscPoNazwie(wzor)
	local grupy: { [Instance]: Model } = {}
	for _, g in wzor:GetChildren() do
		if g:IsA("Model") and trzymana(g, kosciW) then
			local kopia = Instance.new("Model")
			kopia.Name = g.Name
			kopia.Parent = cel
			grupy[g] = kopia
		end
	end
	return przenies(wzor, cel, function(b)
		for g, kopia in grupy do
			if b:IsDescendantOf(g) then
				return true, kopia
			end
		end
		return false, nil
	end, "SpawBroni")
end

--[[ Broń od kowala na kocie Wojowniku i Zwiadowcy (D-207, 1.12.2026). U Maga daje ją Ubieranie (dane strojów kota);
	dla tych klas dane strojów próby mają ludzkie ciało, więc broń kładziemy tu — tym samym sposobem co Ubieranie u kota
	(lustro gałęzi „naKocie” w swiat/stroje_proba/zrodla/Ubieranie.luau): uchwyt akcesorium z ReplicatedStorage/BronieKlas,
	jego zaczep na zaczepie kota z korektą chwytu przedmiotu (akcesorium.kot: zaczep, pos, rot w układzie biblioteki;
	akcesorium wgrane z obrotem Y180 — ta sama korekta w układzie Roblox = pos (−x, y, −z), kąty (−rx, ry, −rz)), grupa
	Bron_<nazwa>. Broń szablonu (startowa w łapie) znika; ze stroju tylko broń (bez ubrań — jak u Maga z rasą).
	stroj: tabela id | nil = strój lokalnego gracza z atrybutu | false = bez. true = broń założona. ]]
-- Karol 18.12 (zadanie: stare bronie zestawów): kołczan łuku na plecach kota — część „Kolczan” akcesorium łuku
-- (obok Handle) z zaczepem ZaczepKolczana i atrybutami KotKosc, KotZaczep, KotPos, KotRot („x,y,z”, układ biblioteki
-- postaci — w Roblox pos (−x, y, −z), kąty (−rx, ry, −rz), jak chwyt broni). Idzie do tej samej grupy Bron_<nazwa>
-- (naRase zostawia grupy Bron_*), spawem SpawKolczana do kości z KotKosc (UpperTorso), więc idzie za klipami.
local function trzyLiczby(v: any): { number }?
	if type(v) ~= "string" then
		return nil
	end
	local t = {}
	for x in string.gmatch(v, "[^,]+") do
		local n = tonumber(x)
		if not n then
			return nil
		end
		table.insert(t, n)
	end
	return if #t == 3 then t else nil
end
local function kolczanLuku(wzorBroni: Instance, model: Model, g: Model)
	local k = wzorBroni:FindFirstChild("Kolczan")
	local z = k and k:FindFirstChild("ZaczepKolczana")
	if not (k and k:IsA("BasePart") and z and z:IsA("Attachment")) then
		return
	end
	local p, r = trzyLiczby(k:GetAttribute("KotPos")), trzyLiczby(k:GetAttribute("KotRot"))
	local kosc = model:FindFirstChild(k:GetAttribute("KotKosc") or "UpperTorso")
	local cel = kosc and kosc:FindFirstChild(k:GetAttribute("KotZaczep") or "BodyBackAttachment")
	if not (p and r and kosc and kosc:IsA("BasePart") and cel and cel:IsA("Attachment")) then
		return
	end
	local korekta = CFrame.new(-p[1], p[2], -p[3]) * CFrame.fromOrientation(math.rad(-r[1]), math.rad(r[2]), math.rad(-r[3]))
	local c0 = cel.CFrame * korekta * z.CFrame:Inverse()
	local h = k:Clone()
	h.Anchored = false
	h.CanCollide, h.CanTouch, h.CanQuery, h.Massless = false, false, false, true
	for _, x in h:GetChildren() do
		if spaw(x) or x:IsA("LuaSourceContainer") then
			x:Destroy()
		end
	end
	h.CFrame = kosc.CFrame * c0
	local w = Instance.new("Weld")
	w.Name = "SpawKolczana"
	w.Part0, w.Part1, w.C0 = kosc, h, c0
	w.Parent = h
	h.Parent = g
	model:SetAttribute("KolczanLuku", true)
end

-- kopia uchwytu broni (MeshPart z zaczepem dłoni i częściami efektów) w łapie kota: zaczep kota `cel`, korekta chwytu
-- p, r w układzie biblioteki postaci; zwraca uchwyt i grupę `nazwaGrupy`
local function wlozUchwyt(model: Model, uchwyt: BasePart, zaczepBroni: Attachment, cel: Attachment, p: any, r: any, nazwaGrupy: string): (BasePart, Model)
	local kosc = cel.Parent :: BasePart
	local korekta = CFrame.new(-p[1], p[2], -p[3]) * CFrame.fromOrientation(math.rad(-r[1]), math.rad(r[2]), math.rad(-r[3]))
	local h = uchwyt:Clone()
	h.Anchored = false
	h.CanCollide, h.CanTouch, h.CanQuery, h.Massless = false, false, false, true
	for _, x in h:GetChildren() do
		if spaw(x) or x:IsA("LuaSourceContainer") then
			x:Destroy()
		end
	end
	local c0 = cel.CFrame * korekta * zaczepBroni.CFrame:Inverse()
	h.CFrame = kosc.CFrame * c0
	local w = Instance.new("Weld")
	w.Name = "SpawStroju"
	w.Part0 = kosc
	w.Part1 = h
	w.C0 = c0
	w.Parent = h
	local g = Instance.new("Model")
	g.Name = nazwaGrupy
	h.Parent = g
	g.Parent = model
	return h, g
end

local function bronKowalaKota(klucz: string, wzor: Model, model: Model, stroj: any, kto: Player?): boolean
	if stroj == false then
		return false
	end
	local U = modulUbierania()
	if not U or not kotBezDanychKota(U, klucz, wzor) then
		return false
	end
	-- 6.12 (Paweł): strój widoczny = przymierzalnia + broń i tarcza założone z kuźni (U.strojWidoczny; starszy moduł
	-- Ubierania bez tej funkcji = jak dotąd)
	local ids = if type(stroj) == "table" then stroj
		else (U.strojWidoczny or U.strojGracza)(kto or game:GetService("Players").LocalPlayer, klucz)
	local bronie = game:GetService("ReplicatedStorage"):FindFirstChild("BronieKlas")
	if type(ids) ~= "table" or not bronie then
		return false
	end
	local ustawiono, maBron, maTarcze = false, false, false
	for _, id in ids do
		local prz = U.D.przedmioty[id]
		local a = prz and prz.akcesorium
		-- 3.12.2026: tarcza Wojownika (slot OffHand, lewa łapa kota) obok broni — po jednej z każdego slotu
		local tarcza = prz ~= nil and prz.slot == "OffHand"
		if a and ((tarcza and maTarcze) or (not tarcza and maBron)) then
			continue
		end
		local wzorBroni = a and a.kot and bronie:FindFirstChild(a.nazwa)
		local uchwyt = wzorBroni and wzorBroni:FindFirstChild("Handle")
		local zaczepBroni = uchwyt and uchwyt:FindFirstChild(a.zaczep)
		local cel = zaczepBroni and model:FindFirstChild(a.kot.zaczep, true)
		if not (zaczepBroni and zaczepBroni:IsA("Attachment") and uchwyt:IsA("BasePart") and cel and cel:IsA("Attachment")
			and cel.Parent and cel.Parent:IsA("BasePart")) then
			continue
		end
		local kosci = koscPoNazwie(model)
		for _, g in model:GetChildren() do
			if not tarcza and g:IsA("Model") then
				local k = koscTrzymana(g, kosci)
				if k and k.Name ~= "LeftHand" then
					g:Destroy()
				end
			end
		end
		local p, r = a.kot.pos, a.kot.rot
		-- D-222: chwyt walki rodzaju broni (proca od kowala trzymana jak proca startowa — tak liczone są klipy)
		local rb = Tabela.rodzajeBroni and Tabela.rodzajeBroni[id]
		local cw = rb and Tabela.chwytWalki and Tabela.chwytWalki[rb]
		if cw then
			p, r = cw.pos, cw.rot
		end
		local h, g = wlozUchwyt(model, uchwyt, zaczepBroni, cel, p, r, (if tarcza then "Tarcza_" else "Bron_") .. a.nazwa)
		h.Name = a.nazwa
		if not tarcza then
			kolczanLuku(wzorBroni, model, g) -- Karol 18.12 (zadanie: stare bronie zestawów): kołczan na plecach
		end
		if tarcza then
			maTarcze = true
			model:SetAttribute("TarczaKowala", id)
			-- 7.12.2026 (regresja 6.12: „blok Wojownika bronią zamiast tarczą”): szablon kota-wojownika nie ma
			-- Punkt_Tarcza, a odtwarzacz bez niego robi paradę bronią — punkt na środku tarczy w łapie, iskry bloku tam
			if not model:FindFirstChild("Punkt_Tarcza", true) then
				local pt = Instance.new("Attachment")
				pt.Name = "Punkt_Tarcza"
				pt.Parent = h
			end
		else
			maBron = true
			model:SetAttribute("StrojBronie", 1)
			model:SetAttribute("BronKowala", id)
		end
		ustawiono = true
	end
	return ustawiono
end

-- zasięg brył wzdłuż osi `os` od punktu `o` (od, do)
local function zakres(czesci: { BasePart }, o: Vector3, os: Vector3): (number, number)
	local od, doo = math.huge, -math.huge
	for _, c in czesci do
		local cf, r = c.CFrame, c.Size
		local pol = math.abs(cf.XVector:Dot(os)) * r.X / 2 + math.abs(cf.YVector:Dot(os)) * r.Y / 2
			+ math.abs(cf.ZVector:Dot(os)) * r.Z / 2
		local s = (c.Position - o):Dot(os)
		od, doo = math.min(od, s - pol), math.max(doo, s + pol)
	end
	return od, doo
end

local function bryly0(m: Instance): { BasePart }
	local t = {}
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			table.insert(t, d)
		end
	end
	return t
end

--[[ Broń startowa klasy ze świata: gracz bez broni od kowala nosi w świecie WyborKlasyModele.Weapon_<Klasa>_Kot (tak
	wybiera klient Pawła; Mag — kostur spiralny, nie kryształowy kostur Kota-Maga). W walce stawiamy ją w miejscu broni
	szablonu: pivot modelu = chwyt, oś broni = +Y modelu (umowa modeli broni) wzdłuż osi Y kości broni szablonu,
	długość i położenie jak broń szablonu (od jej dolnego do górnego końca — kostur od ziemi nad głowę), bok jak oś X
	kości; każda bryła ze spawem do tej kości, więc broń idzie za klipami (także w upadku). Punkty Punkt_* bez zmian.
	false = brak modelu broni albo broni szablonu (zostaje broń szablonu). ]]
local KLASA_GRY = { mag = "Mage", wojownik = "Warrior", zwiadowca = "Scout" }
local function bronStartowa(klucz: string, wzor: Model, model: Model): boolean
	local klasa = KLASA_GRY[klucz]
	local modele = game:GetService("ReplicatedStorage"):FindFirstChild("WyborKlasyModele")
	local w = klasa and modele and (modele:FindFirstChild("Weapon_" .. klasa .. "_Kot") or modele:FindFirstChild("Weapon_" .. klasa))
	if not (w and w:IsA("Model")) then
		return false
	end
	-- 25.12.2026 (D-342): gładka broń startowa — siatka z zaczepem dłoni i chwytem kota w atrybutach modelu, wkładana do
	-- łapy tak samo jak broń od kowala (własna długość, gumka procy ze swoimi zaczepami)
	local siatka = w:FindFirstChild("Siatka")
	local zb = siatka and siatka:FindFirstChild("RightGripAttachment")
	if siatka and siatka:IsA("BasePart") and zb and zb:IsA("Attachment") then
		local cel = model:FindFirstChild(tostring(w:GetAttribute("KotZaczep")), true)
		local p, r = trzyLiczby(w:GetAttribute("KotPos")), trzyLiczby(w:GetAttribute("KotRot"))
		if not (cel and cel:IsA("Attachment") and cel.Parent and cel.Parent:IsA("BasePart") and p and r) then
			return false
		end
		wlozUchwyt(model, siatka, zb, cel, p, r, "BronStartowa_" .. w.Name)
		return true
	end
	local kosciW, kosciM = koscPoNazwie(wzor), koscPoNazwie(model)
	local grupa, koscW
	for _, g in wzor:GetChildren() do
		local k = if g:IsA("Model") then koscTrzymana(g, kosciW) else nil
		if k and k.Name ~= "LeftHand" then
			grupa, koscW = g, k
			break
		end
	end
	local kosc = koscW and kosciM[koscW.Name]
	if not (grupa and koscW and kosc) then
		return false
	end
	local os = koscW.CFrame.UpVector
	local czesciW = bryly0(grupa)
	local od, doo = zakres(czesciW, koscW.Position, os)
	local c = w:Clone()
	local piv = c:GetPivot()
	local odB, doB = zakres(bryly0(c), piv.Position, piv.UpVector)
	if #czesciW == 0 or doB - odB < 0.05 or doo - od < 0.05 then
		c:Destroy()
		return false
	end
	local k = (doo - od) / (doB - odB)
	if math.abs(k - 1) > 0.01 then
		c:ScaleTo(c:GetScale() * k) -- skala wokół pivotu (chwytu)
	end
	-- bok broni szablonu: środek jej brył bez składowej wzdłuż osi
	local srodek = Vector3.zero
	for _, p in czesciW do
		srodek += p.Position
	end
	srodek = srodek / #czesciW - koscW.Position
	srodek -= os * srodek:Dot(os)
	local lokalnie = koscW.CFrame:ToObjectSpace(CFrame.fromMatrix(
		koscW.Position + srodek + os * (od - odB * k), koscW.CFrame.RightVector, os))
	c:PivotTo(kosc.CFrame * lokalnie)
	local g = Instance.new("Model")
	g.Name = "BronStartowa_" .. w.Name
	for _, p in c:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored = false
			p.CanCollide, p.CanTouch, p.CanQuery, p.Massless = false, false, false, true
			for _, x in p:GetChildren() do
				if spaw(x) or x:IsA("LuaSourceContainer") then
					x:Destroy()
				end
			end
		end
	end
	for _, p in c:GetDescendants() do
		if p:IsA("BasePart") then
			local sp = Instance.new("Weld")
			sp.Name = "SpawBroni"
			sp.Part0 = kosc
			sp.Part1 = p
			sp.C0 = kosc.CFrame:ToObjectSpace(p.CFrame)
			sp.Parent = p
		end
	end
	for _, x in c:GetChildren() do
		x.Parent = g
	end
	c:Destroy()
	g.Parent = model
	return true
end

--[[ Gumka procy startowej w walce (3.12.2026, jak proca od kowala — Karol: „proca ma być skierowana do przeciwnika”).
	Proca startowa (grupa szablonu z bryłami GUMA_PROCY albo model ze świata BronStartowa_Weapon_Scout_Kot) ma gumki,
	skórkę i kamyk jako sztywne bryły. Tu znikają, a w ich miejsce na jednej z brył procy (nośnik) powstają zaczepy
	Guma_Gora, Guma_Dol (końce pasków przy ramionach widełek), Guma_Srodek i Guma_Naciag (skórka), dwa Beam i części
	Guma_Kieszonka, Guma_Kamyk ze spawem RuchEfektu — te same, które importer daje procy od kowala; naciąga je lewa
	łapa (CieciwaLuku), a kamyk startuje ze środka widełek (Aktor:punkt). Bryły gumy w modelu ze świata (bez nazw)
	to te, które leżą w miejscu brył gumy szablonu (≤ 0,12 studa od nich względem kości broni, ta sama klasa).
	Brak którejkolwiek bryły = proca zostaje ze sztywną gumką (false). ]]
local GUMA_PROCY = { "Guma 0", "Guma 1", "Skorka", "Kamyk" }
local function gumaProcyStartowej(wzor: Model, model: Model): boolean
	for _, d in model:GetDescendants() do
		if d:IsA("Attachment") and d.Name == "Guma_Naciag" then
			return false -- proca od kowala: gumka z importu
		end
	end
	local wzorGrupa: Model? = nil
	for _, g in wzor:GetChildren() do
		if g:IsA("Model") and g:FindFirstChild("Skorka", true) and g:FindFirstChild("Guma 0", true) then
			wzorGrupa = g
			break
		end
	end
	if not wzorGrupa then
		return false
	end
	local grupa: Model? = nil
	for _, g in model:GetChildren() do
		if g:IsA("Model") and (g.Name == wzorGrupa.Name or string.sub(g.Name, 1, 13) == "BronStartowa_") then
			grupa = g
			break
		end
	end
	local kosciW, kosciM = koscPoNazwie(wzor), koscPoNazwie(model)
	local koscW = koscTrzymana(wzorGrupa, kosciW)
	local kosc = koscW and kosciM[koscW.Name]
	if not (grupa and koscW and kosc) then
		return false
	end
	local czesci = {}
	for _, d in grupa:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			table.insert(czesci, d)
		end
	end
	local gumy: { [string]: BasePart } = {}
	local zajete = {}
	for _, nazwa in GUMA_PROCY do
		local w = wzorGrupa:FindFirstChild(nazwa, true)
		if not (w and w:IsA("BasePart")) then
			return false
		end
		local lokW = koscW.CFrame:ToObjectSpace(w.CFrame).Position
		local naj, odl = nil, 0.12
		for _, c in czesci do
			if not zajete[c] and c.Name == nazwa then
				naj, odl = c, -1
				break
			end
			if not zajete[c] and c.ClassName == w.ClassName then
				local d = (kosc.CFrame:ToObjectSpace(c.CFrame).Position - lokW).Magnitude
				if d < odl then
					naj, odl = c, d
				end
			end
		end
		if not naj then
			return false
		end
		gumy[nazwa] = naj
		zajete[naj] = true
	end
	local nosnik: BasePart? = nil
	for _, c in czesci do
		if not zajete[c] and (nosnik == nil or c.Size.Magnitude > (nosnik :: BasePart).Size.Magnitude) then
			nosnik = c
		end
	end
	if not nosnik then
		return false
	end
	local skorka, kamyk = gumy["Skorka"], gumy["Kamyk"]
	-- koniec paska gumy przy ramieniu widełek: ten dalej od skórki
	local function koniecPaska(g: BasePart): Vector3
		local a = g.CFrame * Vector3.new(0, g.Size.Y / 2, 0)
		local b = g.CFrame * Vector3.new(0, -g.Size.Y / 2, 0)
		return if (a - skorka.Position).Magnitude >= (b - skorka.Position).Magnitude then a else b
	end
	local function zaczep(nazwa: string, swiat: Vector3): Attachment
		local a = Instance.new("Attachment")
		a.Name = nazwa
		a.CFrame = CFrame.new(nosnik.CFrame:PointToObjectSpace(swiat))
		a.Parent = nosnik
		return a
	end
	local g = zaczep("Guma_Gora", koniecPaska(gumy["Guma 0"]))
	local d = zaczep("Guma_Dol", koniecPaska(gumy["Guma 1"]))
	local s = zaczep("Guma_Srodek", skorka.Position)
	local n = zaczep("Guma_Naciag", skorka.Position)
	local pasek = gumy["Guma 0"]
	local szer = math.max(0.05, math.min(pasek.Size.X, pasek.Size.Z))
	for _, para in { { "Guma_Gorna", g, n }, { "Guma_Dolna", n, d } } do
		local b = Instance.new("Beam")
		b.Name = para[1]
		b.Attachment0, b.Attachment1 = para[2], para[3]
		b.Color = ColorSequence.new(pasek.Color)
		b.Transparency = NumberSequence.new(0)
		b.Width0, b.Width1 = szer, szer
		b.FaceCamera = true
		b.Segments = 1
		b.Texture = ""
		b.Parent = nosnik
	end
	-- kieszonka i kamyk: kopie skórki i kamyka, spaw RuchEfektu w samej części (CieciwaLuku przesuwa jego C0)
	for nazwa, wz in { Guma_Kieszonka = skorka, Guma_Kamyk = kamyk } do
		local c = wz:Clone()
		c.Name = nazwa
		for _, x in c:GetChildren() do
			if spaw(x) or x:IsA("Attachment") or x:IsA("LuaSourceContainer") then
				x:Destroy()
			end
		end
		c.Anchored = false
		c.CanCollide, c.CanTouch, c.CanQuery, c.Massless = false, false, false, true
		c.CFrame = nosnik.CFrame * CFrame.new(s.Position)
		local w = Instance.new("Weld")
		w.Name = "RuchEfektu"
		w.Part0, w.Part1, w.C0 = nosnik, c, CFrame.new(s.Position)
		w.Parent = c
		c.Parent = nosnik
	end
	for _, x in gumy do
		x:Destroy()
	end
	model:SetAttribute("GumaProcyStartowej", true)
	return true
end

local function naRase(klucz: string, wzor: Model, model: Model, rasaWzor: Model): number
	local kosci = koscPoNazwie(model)
	local stawyAktora = stawy(model)
	-- strój klasy precz: wszystkie bryły na kościach i grupy poza bronią; broń w prawej łapie zostaje tylko od kowala
	-- (Bron_*, jak w świecie) — bez niej, też jak w świecie, broń startowa klasy (bronStartowa); druga ręka zostaje
	local zKowala = false
	for _, g in model:GetChildren() do
		if g:IsA("Model") and string.sub(g.Name, 1, 5) == "Bron_" then
			zKowala = true
		end
	end
	for _, g in model:GetChildren() do
		if g:IsA("Model") and string.sub(g.Name, 1, 5) ~= "Bron_" then
			local k = koscTrzymana(g, kosci)
			if not (k and k.Name == "LeftHand") then
				g:Destroy()
			end
		end
	end
	for nazwa, k in kosci do
		if nazwa ~= "HumanoidRootPart" and stawyAktora[nazwa] then
			for _, c in k:GetChildren() do
				if c:IsA("BasePart") then
					c:Destroy()
				end
			end
		end
	end
	local n = przenies(rasaWzor, model, function()
		return true, nil
	end, "SpawRasy")
	if not zKowala and not bronStartowa(klucz, wzor, model) then
		bronSzablonu(wzor, model)
	end
	return n
end

-- model w wyglądzie rasy (zmienia `model` w miejscu); nil = bez rasy (brak, inny szkielet, nie klasa gracza)
local function zRasa(klucz: string, wpis: any, wzor: Model, model: Model, rasa: any, kto: Player?): string?
	if rasa == false or wpis.rola ~= "klasa" then
		return nil
	end
	if rasa == nil then
		local lp = kto or game:GetService("Players").LocalPlayer
		rasa = lp and lp:GetAttribute("Race")
	end
	local rw = wzorRasy(rasa)
	if not rw or not Aktorzy.tenSamSzkielet(model, rw) then
		return nil
	end
	local n = naRase(klucz, wzor, model, rw)
	model:SetAttribute("Rasa", rasa)
	model:SetAttribute("RasaBryly", n)
	return rasa
end

-- rodzaj broni w łapie aktora (D-222): broń od kowala (atrybut BronKowala) albo broń startowa klasy
function Aktorzy.rodzajBroni(klucz: string, model: Model): string?
	local id = model:GetAttribute("BronKowala")
	if type(id) ~= "string" and Tabela.rodzajeBroni then
		-- 3.12.2026: broń Maga zakłada moduł strojów (grupa Bron_<id>, bez atrybutu BronKowala) — rodzaj z nazwy grupy
		-- (różdżka, wędka, kij do selfie…; ruch Maga i tak ten sam — czar kostura)
		for _, g in model:GetChildren() do
			local nazwa = g.Name
			if g:IsA("Model") and string.sub(nazwa, 1, 5) == "Bron_" and Tabela.rodzajeBroni[string.sub(nazwa, 6)] then
				id = string.sub(nazwa, 6)
				break
			end
		end
	end
	local r = type(id) == "string" and Tabela.rodzajeBroni and Tabela.rodzajeBroni[id] or nil
	if r == nil and Tabela.bronStartowa then
		r = Tabela.bronStartowa[klucz]
	end
	return r
end

function Aktorzy.model(klucz: string, opcje: any?): Model
	opcje = opcje or {}
	local wpis = Tabela.aktorzy[klucz]
	if not wpis then
		error("Aktorzy: nieznany aktor " .. tostring(klucz))
	end
	local wzor = szablon(klucz)
	local kto = opcje.gracz
	local model = zeStrojem(klucz, wzor, opcje.stroj, kto) or wzor:Clone()
	local okB, bladB = pcall(bronKowalaKota, klucz, wzor, model, opcje.stroj, kto)
	if not okB then
		warn("[TestWalki2] aktor " .. klucz .. " bez broni kowala (broń startowa): " .. tostring(bladB))
	end
	local ok, blad = pcall(zRasa, klucz, wpis, wzor, model, opcje.rasa, kto)
	if not ok then
		warn("[TestWalki2] aktor " .. klucz .. " bez wyglądu rasy (dawny wygląd): " .. tostring(blad))
		model:Destroy()
		model = zeStrojem(klucz, wzor, opcje.stroj, kto) or wzor:Clone()
		pcall(bronKowalaKota, klucz, wzor, model, opcje.stroj, kto)
	end
	if wpis.rola == "klasa" then
		local okG, bladG = pcall(gumaProcyStartowej, wzor, model)
		if not okG then
			warn("[TestWalki2] aktor " .. klucz .. " z procą startową bez gumki: " .. tostring(bladG))
		end
		model:SetAttribute("RodzajBroni", Aktorzy.rodzajBroni(klucz, model))
	end
	return model
end

------------------------------------------------------------------ obrys
--[[ Skorupa („odwrócona powłoka”): czarna kopia bryły powiększona o OBRYS_GRUBOSC z każdej strony, z siatką
	o UJEMNEJ skali — wtedy silnik rysuje jej tylne ściany, więc z bryły wystaje tylko czarny brzeg sylwetki.
	Sprawdzone 14.11.2026 w Studio: ujemna skala działa TYLKO dla siatki z pliku (MeshType.FileMesh); dla typów
	wbudowanych (Brick, Wedge, Sphere…) skala bierze moduł i kopia zasłania bryłę w całości. Bez uploadu mamy jedną
	pewną siatkę-klocek wbudowaną w klienta: rbxasset://fonts/leftarm.mesh (ręka R6, 1 × 2 × 1 studa, lekko
	zaokrąglone krawędzie). Dlatego skorupę dostają tylko bryły-klocki; kliny, walce i kule zostają bez obrysu
	(prostopadłościan wokół klina zasłoniłby jego skos czarnym trójkątem). ]]
local SIATKA_KLOCKA = "rbxasset://fonts/leftarm.mesh"
local ROZMIAR_SIATKI = Vector3.new(1, 2, 1)

local function klocek(c: BasePart): boolean
	if c:IsA("WedgePart") or c:IsA("CornerWedgePart") or not c:IsA("Part") then
		return false
	end
	local sm = c:FindFirstChildOfClass("SpecialMesh")
	if sm then
		return sm.MeshType == Enum.MeshType.Brick
	end
	return (c :: Part).Shape == Enum.PartType.Block
end

-- bryły widoczne (bez korzenia, kości i dodatków obrysu)
local function bryly(model: Model): { BasePart }
	local wynik = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 and d.Name ~= "HumanoidRootPart" and d:GetAttribute("Obrys") == nil
			and d:GetAttribute("Punkt") == nil then
			table.insert(wynik, d)
		end
	end
	return wynik
end

function Aktorzy.obrys(model: Model, tryb: string?)
	tryb = tryb or Ustawienia.OBRYS
	local stary = model:FindFirstChild("ObrysHighlight")
	if stary then
		stary:Destroy()
	end
	local staraSkorupa = model:FindFirstChild("ObrysSkorupa")
	if staraSkorupa then
		staraSkorupa:Destroy()
	end
	if tryb == "highlight" then
		local h = Instance.new("Highlight")
		h.Name = "ObrysHighlight"
		h.FillTransparency = 1
		h.OutlineColor = Ustawienia.KOLORY.tusz
		h.OutlineTransparency = 0
		h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.Adornee = model
		h.Parent = model
		return 1
	elseif tryb == "skorupa" then
		local g = Ustawienia.OBRYS_GRUBOSC
		local folder = Instance.new("Folder")
		folder.Name = "ObrysSkorupa"
		local n = 0
		for _, c in bryly(model) do
			local r = c.Size
			-- bryły skóry (galareta slime'a) zgniata siatka co klatkę, a skorupa jest sztywną kopią rozmiaru spoczynku —
			-- przy przysiadzie i w kałuży wystawałaby czarną ramą, więc skóra nie dostaje skorupy (D8)
			if math.min(r.X, r.Y, r.Z) < Ustawienia.OBRYS_MIN or not klocek(c) or c:GetAttribute("Skora") then
				continue
			end
			local s = Instance.new("Part")
			s.Name = "Skorupa"
			s:SetAttribute("Obrys", true)
			s.Size = r + Vector3.one * (2 * g)
			s.CFrame = c.CFrame
			s.Color = Ustawienia.KOLORY.tusz
			s.Material = Enum.Material.SmoothPlastic
			s.CastShadow = false
			s.CanCollide = false
			s.CanTouch = false
			s.CanQuery = false
			s.Massless = true
			s.Anchored = false
			s.TopSurface = Enum.SurfaceType.Smooth
			s.BottomSurface = Enum.SurfaceType.Smooth
			local sm = Instance.new("SpecialMesh")
			sm.MeshType = Enum.MeshType.FileMesh
			sm.MeshId = SIATKA_KLOCKA
			sm.Scale = -(s.Size / ROZMIAR_SIATKI) -- ujemna skala odwraca ściany: widać tylko tylne ściany = obrys
			sm.Parent = s
			local w = Instance.new("Weld")
			w.Part0 = c
			w.Part1 = s
			w.C0 = CFrame.identity
			w.Parent = s
			s.Parent = folder
			n += 1
		end
		folder.Parent = model
		return n
	end
	return 0
end

------------------------------------------------------------------ aktor
function Aktorzy.nowy(klucz: string, cfZiemi: CFrame, opcje: any?)
	opcje = opcje or {}
	local wpis = Tabela.aktorzy[klucz]
	if not wpis then
		error("Aktorzy: nieznany aktor " .. tostring(klucz))
	end
	local d = dane(klucz)
	local model = Aktorzy.model(klucz, opcje)
	model.Name = klucz .. "_lokalny"
	model:SetAttribute("Lokalny", true)
	local hrp = model:FindFirstChild("HumanoidRootPart") :: BasePart
	hrp.Anchored = true
	model:PivotTo(cfZiemi)
	local self = setmetatable({}, Aktor)
	self.klucz = klucz
	self.wpis = wpis
	self.model = model
	self.hrp = hrp
	self.przesuniecieKorzenia = CFrame.new(wpis.hrp[1], wpis.hrp[2], wpis.hrp[3])
	self.liczbaCzesci = #bryly(model)
	local rb = model:GetAttribute("RodzajBroni")
	self.rodzajBroni = if type(rb) == "string" then rb else nil
	Aktorzy.obrys(model, opcje.obrys)
	if Ustawienia.POKAZ_PUNKTOW then
		for _, a in model:GetDescendants() do
			if a:IsA("Attachment") and a.Name:sub(1, 6) == "Punkt_" then
				local k = Instance.new("Part")
				k.Name = a.Name .. "_znacznik"
				k:SetAttribute("Punkt", true)
				k.Shape = Enum.PartType.Ball
				k.Size = Vector3.one * 0.35
				k.Material = Enum.Material.Neon
				k.Color = Color3.fromRGB(255, 40, 200)
				k.CanCollide, k.CanTouch, k.CanQuery, k.Massless, k.CastShadow = false, false, false, true, false
				k.CFrame = a.WorldCFrame
				local w = Instance.new("Weld")
				w.Part0 = a.Parent :: BasePart
				w.Part1 = k
				w.C0 = a.CFrame
				w.Parent = k
				k.Parent = model
			end
		end
	end
	model.Parent = opcje.rodzic or kontener
	self.liczbaInstancji = #model:GetDescendants() + 1
	self.klipy = Klipy.nowy(model, d, { reczny = opcje.reczny })
	self.cieciwa = if CieciwaLuku.podepnij then CieciwaLuku.podepnij(self) else nil -- łuk z zaczepami cięciwy
	if not opcje.bezSpoczynku then
		self:spoczynek(0)
	end
	return self
end

function Aktor:maKlip(akcja: string): string?
	-- 25.12.2026 (D-342, D-345): z tarczą w łapie blok gra klip tarczy (aktorzy.py „tarcza”), bez niej paradę bronią
	local kt = self.wpis.klipyTarczy
	if kt and type(kt[akcja]) == "string" and self.model:GetAttribute("TarczaKowala") then
		return kt[akcja]
	end
	return Aktorzy.klip(self.klucz, akcja, self.rodzajBroni)
end

function Aktor:chwila(akcja: string): number?
	local k = self:maKlip(akcja)
	return k and self.wpis.chwile[k] or nil
end

function Aktor:graj(akcja: string, opcje: any?)
	local nazwa = self:maKlip(akcja)
	if not nazwa then
		return nil
	end
	opcje = opcje or {}
	if akcja == "spoczynek" and opcje.petla == nil then
		opcje.petla = true
	end
	local tor = self.klipy:graj(nazwa, opcje)
	-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
	-- dziennik zagranych klipów (próby kotów klas, 1.12.2026): „klip:długość s:prędkość@zegar,…” w atrybucie modelu
	if tor then
		local m = self.model
		local zagrane = m:GetAttribute("ZagraneKlipy")
		zagrane = if type(zagrane) == "string" then zagrane else ""
		if #zagrane < 4000 then
			m:SetAttribute("ZagraneKlipy", string.format("%s%s%s:%.2f:%.2f@%.2f", zagrane, if zagrane == "" then "" else ",",
				nazwa, tor.dlugosc or 0, opcje.predkosc or 1, os.clock()))
		end
	end
	-- @/proby
	if tor and opcje.naTrafieniu then
		local s = self.wpis.chwile[nazwa]
		if s == nil or s <= 0 then
			s = tor.dlugosc * 0.5
		end
		tor:naChwili(s, opcje.naTrafieniu)
	end
	return tor
end

function Aktor:spoczynek(przejscie: number?)
	return self:graj("spoczynek", { przejscie = przejscie or Ustawienia.PRZEJSCIE_KLIPOW, petla = true })
end

function Aktor:ustaw(cfZiemi: CFrame)
	self.hrp.CFrame = cfZiemi * self.przesuniecieKorzenia
end

function Aktor:cfZiemi(): CFrame
	return self.hrp.CFrame * self.przesuniecieKorzenia:Inverse()
end

function Aktor:punkt(nazwa: string): CFrame?
	if nazwa == "Pasek" then
		return self:cfZiemi() * CFrame.new(0, self.wpis.pasek, 0)
	end
	-- proca z gumką (3.12.2026, Karol: „proca ma być skierowana do przeciwnika”): kamyk startuje ze środka widełek
	-- procy, którą kot NAPRAWDĘ trzyma (końce gumek Guma_Gora / Guma_Dol), a nie z punktu procy startowej szablonu
	local cc = self.cieciwa
	if nazwa == "Pocisk" and cc and cc.rodzaj and cc.rodzaj.nazwa == "proca" and cc.gora.Parent and cc.dol.Parent then
		return CFrame.new((cc.gora.WorldPosition + cc.dol.WorldPosition) / 2)
	end
	-- D-222: punkt według rodzaju broni (łuk w lewej łapie: strzała leci z łuku, punkt PociskLuk)
	local pb = self.rodzajBroni and self.wpis.punktyBroni and self.wpis.punktyBroni[self.rodzajBroni]
	local a = self.model:FindFirstChild("Punkt_" .. ((pb and pb[nazwa]) or nazwa), true)
	return if a and a:IsA("Attachment") then a.WorldCFrame else nil
end

function Aktor:obrys(tryb: string)
	return Aktorzy.obrys(self.model, tryb)
end

function Aktor:przezroczystosc(x: number)
	for _, d in self.model:GetDescendants() do
		if d:IsA("BasePart") then
			d.LocalTransparencyModifier = x
		end
	end
end

function Aktor:zniszcz()
	if self.klipy then
		self.klipy:zniszcz()
	end
	self.model:Destroy()
end

return Aktorzy
