--!nonstrict
--[[
	KotRasySwiatClient — PODGLĄD u Pawła (26.11), propozycja: po wyborze klasy i rasy każdy gracz chodzi po świecie
	kotem swojej rasy (modele według rzutów Pawła: swiat/postacie/koty_wg_rzutow.py + kot_demon.wg_rzutow; wzory
	z klipami w ReplicatedStorage.KotyRasSwiat.Race_<Id>, tools/studio/koty_wg_rzutow_swiat.luau). Koty wszystkich
	graczy składa każdy klient u siebie (rasa i klasa to atrybuty gracza, widoczne dla wszystkich).

	Postać Roblox zostaje (fizyka, sterowanie, kamera); awatar jest chowany przez Transparency (z zapamiętaniem
	dawnych wartości), kot stoi w jego miejscu i znika razem z nim (LocalTransparencyModifier głowy — walka, stół
	mistrza gier, pierwsza osoba). Bohatera klasy z pakietu Karola wyłącza w czasie gry serwer
	(src/server/KotRasySwiat.server.luau) jego własnym wyłącznikiem; pliki Karola bez zmian.

	Animacje (klipy z AnimSaves figury, Animator): spoczynek, chód, bieg, skok, spadanie, upadek po śmierci —
	idle / chod / upadek to klipy Kota-Maga Karola, bieg / skok / spadanie dorobione 26.11 (koty_wg_rzutow.klipy_ruchu).
	Klipy rejestruje KeyframeSequenceProvider — działa TYLKO w Studio; do prawdziwej gry trzeba je wgrać.
	Gdy inny skrypt przejmie awatara (wyłączony skrypt Animate — dziś scenka kłódki swiat/brama_klodka; dawniej trening
	AFK, który wypadł z gry 30.11.2026), kot przejmuje pozy jego stawów co klatkę (te same nazwy stawów).

	Broń (założona u kowala albo w kuźni) w świecie jest zawsze schowana — od 7.12.2026 (D-244) nie ma slotu „1” ani
	wyjmowania; widać ją tylko w przymiarce admina i w walce (moduł walki). Prawa łapa pracuje jak lewa. Tarcza
	Wojownika zostaje na lewej łapie.

	Wyłącznik: atrybut Wlaczone folderu KotyRasSwiat; skala kota: atrybut Skala.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local KSP = game:GetService("KeyframeSequenceProvider")

local player = Players.LocalPlayer
local folder = RS:WaitForChild("KotyRasSwiat", 30)
if not folder then
	return
end
local bronEv = RS:WaitForChild("KotRasySwiatBron", 10)

local KLIPY = { "idle", "chod", "bieg", "skok", "spadanie", "upadek", "czar", "wiwat", "atak", "kula_ognia",
	"lodowy_pocisk", "bariera", "unik", "trafienie", "awans" }
local RUCH = { idle = true, chod = true, bieg = true, skok = true, spadanie = true } -- klipy w pętli
local AKCJE = { "czar", "wiwat", "atak", "kula_ognia", "lodowy_pocisk", "bariera", "unik", "trafienie", "upadek" }
local STAWY_PRAWEJ = { "RightShoulder", "RightElbow", "RightWrist" }

local lokalne = Instance.new("Folder")
lokalne.Name = "KotyRasSwiatLokalne"
lokalne.Parent = workspace

local idKlipu: { [string]: string } = {} -- klipy są wspólne dla wszystkich ras (ten sam szkielet): rejestrujemy raz
-- agent Karola, 10.12.2026 (blokada B4 i telefon): klipy z danych (ReplicatedStorage.Shared.KlipyKota — próbki pozy
-- przepisane z AnimSaves, tools/studio/klipy_kota_z_animsaves.py) grają także w opublikowanej grze, bez wgrywania
-- animacji. Tory mają te same pola i metody co AnimationTrack, więc reszta skryptu się nie zmienia. Dawna droga
-- (KeyframeSequenceProvider, tylko Studio) wraca atrybutem folderu KotyRasSwiat: KlipyZAnimatora = true.
local KlipyKota: any = nil
do
	local wspolne = RS:WaitForChild("Shared", 10)
	local modul = wspolne and wspolne:WaitForChild("KlipyKota", 10)
	if modul and modul:IsA("ModuleScript") and folder:GetAttribute("KlipyZAnimatora") ~= true then
		local ok, wynik = pcall(require, modul)
		if ok and type(wynik) == "table" and wynik.gotowe() then
			KlipyKota = wynik
		else
			warn("[KotRasySwiat] KlipyKota nie wczytały się — zostaje Animator (tylko Studio): " .. tostring(wynik))
		end
	end
end
local koty: { [Player]: any } = {}

-- Emotka kota na prośbę innego skryptu klienta (Paweł 23.12.2026: awans = skok z obrotem). AwansClient woła
-- workspace.KotyRasSwiatLokalne.EmotkaKota:Fire(gracz, "awans"). Skok gra zawsze; pozę po lądowaniu przerywa ruch.
-- Kot stoi do kamery zwykle tyłem, więc w locie dokręca się przodem do niej i wraca pod koniec klipu.
local EMOTKI = { awans = { wybicie = 11 / 30, ladowanie = 32 / 30, powrot = 83 / 30, koniec = 94 / 30 } }
local emotkaKota = Instance.new("BindableEvent")
emotkaKota.Name = "EmotkaKota"
emotkaKota.Parent = lokalne
emotkaKota.Event:Connect(function(gracz: Player, nazwa: string)
	local s = koty[gracz]
	local e, t = EMOTKI[nazwa], s and s.tory[nazwa]
	local chrp = s and s.char:FindFirstChild("HumanoidRootPart")
	if not (e and t and chrp) or s.przejety or not s.zywy then
		return
	end
	if s.akcja and s.akcja.IsPlaying then
		s.akcja:Stop(0.1)
	end
	local kam = chrp.CFrame:VectorToObjectSpace(workspace.CurrentCamera.CFrame.Position - chrp.Position)
	local kat = math.deg(math.atan2(-kam.X, -kam.Z)) -- o tyle w lewo jest kamera (kot patrzy w −Z)
	s.emotka = { e = e, tor = t, cel = if kat < -90 then kat + 360 else kat, kat = 0 }
	t:Play(0.08)
	t:AdjustSpeed(1)
	s.akcja = t
end)
local function plynnie(t: number, od: number, do_: number): number
	local u = math.clamp((t - od) / (do_ - od), 0, 1)
	return u * u * (3 - 2 * u)
end
-- dodatkowy obrót kota w tej klatce (stopnie) albo nil, gdy emotka się skończyła
local function obrotEmotki(s: any, hum: Humanoid, dt: number): number?
	local m = s.emotka
	local e, czas = m.e, m.tor.TimePosition
	local dom = if m.cel > 180 then 360 else 0 -- najbliższy kąt „patrzy tam, gdzie postać”
	if hum.MoveDirection.Magnitude > 0.1 or not m.tor.IsPlaying then
		m.ruszyl = true
		if czas > e.ladowanie and m.tor.IsPlaying then
			m.tor:Stop(0.18)
		end
	end
	if m.ruszyl then
		local krok = 900 * dt
		dom = if m.kat > 180 then 360 else 0
		m.kat += math.clamp(dom - m.kat, -krok, krok)
		if not m.tor.IsPlaying and m.kat == dom then
			s.emotka = nil
			return nil
		end
	elseif czas < e.powrot then
		m.kat = m.cel * plynnie(czas, e.wybicie, e.ladowanie)
	else
		m.kat = m.cel + (dom - m.cel) * plynnie(czas, e.powrot, e.koniec)
	end
	return m.kat
end

------------------------------------------------------------ kurz spod łap
-- Kreskówkowy obłoczek (Paweł 26.11): dwie–trzy jasnoszare kulki z czarnym konturem jak reszta gry; szybko rosną,
-- odpływają do tyłu i w górę, potem kurczą się do zera i bledną. Widzi je każdy klient u siebie (koty są lokalne).
local kurz = Instance.new("Model")
kurz.Name = "KotyRasSwiatKurz"
do
	local h = Instance.new("Highlight")
	h.FillTransparency, h.OutlineColor, h.OutlineTransparency = 1, Color3.fromRGB(29, 21, 34), 0.15
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Parent = kurz
end
kurz.Parent = workspace
local KOLORY_KURZU = { Color3.fromRGB(206, 201, 194), Color3.fromRGB(186, 181, 175), Color3.fromRGB(224, 220, 213) }
local los = Random.new()

-- Rysowany kurz z Higgsfield (Paweł 26.11: „bardziej kreskówkowy, z obramowaniem jak nasze”): cztery klatki jednego
-- obłoczka (assets/processed/KurzBiegu1–4.png). Identyfikatory wpisujemy po wgraniu do Roblox; dopóki lista jest
-- pusta, kurz robią kulki poniżej.
local KURZ_KLATKI: { string } = { -- wgrane 26.11 po „tak” Pawła (assets/manifest.json: KurzBiegu1–4)
	"rbxassetid://110676510504127", "rbxassetid://139600645021042", "rbxassetid://109464770833882", "rbxassetid://137204037845094",
}
local ROZMIAR_KLATKI = { 0.55, 0.85, 1.0, 0.8 }

local function obloczekRysowany(poz: Vector3, doTylu: Vector3, skala: number)
	local bok = doTylu:Cross(Vector3.yAxis)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Size = 1, Vector3.one * 0.05
	local start = poz + doTylu * los:NextNumber(0.15, 0.35) + bok * los:NextNumber(-0.2, 0.2) + Vector3.new(0, 0.3 * skala, 0)
	p.Position = start
	local w = 1.1 * skala * los:NextNumber(0.85, 1.15)
	local bb = Instance.new("BillboardGui")
	bb.Adornee, bb.LightInfluence, bb.MaxDistance = p, 0, 120
	bb.Size = UDim2.fromScale(w * ROZMIAR_KLATKI[1], w * ROZMIAR_KLATKI[1])
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency, im.Size, im.ScaleType = 1, UDim2.fromScale(1, 1), Enum.ScaleType.Fit
	im.Image, im.Rotation = KURZ_KLATKI[1], los:NextNumber(-14, 14)
	im.Parent = bb
	bb.Parent = p
	p.Parent = kurz
	TS:Create(p, TweenInfo.new(0.46, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Position = start + doTylu * los:NextNumber(0.35, 0.6) + Vector3.new(0, los:NextNumber(0.3, 0.5), 0) }):Play()
	task.spawn(function()
		for i = 2, 4 do
			task.wait(0.11)
			im.Image = KURZ_KLATKI[i]
			bb.Size = UDim2.fromScale(w * ROZMIAR_KLATKI[i], w * ROZMIAR_KLATKI[i])
		end
		TS:Create(im, TweenInfo.new(0.13), { ImageTransparency = 1 }):Play()
		task.wait(0.14)
		p:Destroy()
	end)
end

function obloczek(poz: Vector3, doTylu: Vector3, skala: number)
	if #KURZ_KLATKI >= 4 then
		obloczekRysowany(poz, doTylu, skala)
		return
	end
	local bok = doTylu:Cross(Vector3.yAxis)
	for i = 1, 3 do
		local p = Instance.new("Part")
		p.Shape = Enum.PartType.Ball
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Material, p.Color = Enum.Material.SmoothPlastic, KOLORY_KURZU[los:NextInteger(1, #KOLORY_KURZU)]
		local r = los:NextNumber(0.3, 0.46) * skala
		local start = poz + doTylu * los:NextNumber(0.1, 0.3) + bok * los:NextNumber(-0.25, 0.25) + Vector3.new(0, r * 0.45, 0)
		p.Size, p.Position, p.Transparency = Vector3.one * r, start, 0.1
		p.Parent = kurz
		local cel = start + doTylu * los:NextNumber(0.25, 0.55) + bok * los:NextNumber(-0.2, 0.2) + Vector3.new(0, los:NextNumber(0.2, 0.45), 0)
		local rosnie = TS:Create(p, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ Size = Vector3.one * r * 2.1, Position = start:Lerp(cel, 0.5) })
		rosnie.Completed:Once(function()
			TS:Create(p, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
				{ Size = Vector3.one * 0.04, Position = cel, Transparency = 0.85 }):Play()
		end)
		rosnie:Play()
		task.delay(0.5 + i * 0.02, function()
			p:Destroy()
		end)
	end
end

------------------------------------------------------------ awatar
local function schowajAwatara(char: Model)
	for _, d in ipairs(char:GetDescendants()) do
		if (d:IsA("BasePart") or d:IsA("Decal")) and d.Transparency < 1 then
			d:SetAttribute("KotRasyT", d.Transparency)
			d.Transparency = 1
		end
	end
end

local function odslonAwatara(char: Model?)
	if not char then
		return
	end
	for _, d in ipairs(char:GetDescendants()) do
		if d:IsA("BasePart") or d:IsA("Decal") then
			local t = d:GetAttribute("KotRasyT")
			if typeof(t) == "number" then
				d.Transparency = t
				d:SetAttribute("KotRasyT", nil)
			end
		end
	end
end

------------------------------------------------------------ budowa kota
local function usun(gracz: Player)
	local s = koty[gracz]
	if not s then
		return
	end
	koty[gracz] = nil
	s.model:Destroy()
	odslonAwatara(s.char)
end

-- agent Karola, 27.11 (Karol: „UI broni … bronie zakładane na kota”): założona broń z puli Lv 1–10. Kowal Karola zakłada
-- ją w przymierzalni (atrybut gracza StrojProba_<klasa> = „id,id,…”, widoczny dla wszystkich); model to Accessory
-- ReplicatedStorage.BronieKlas.<id> (uchwyt Handle, zaczep chwytu = środek pięści, oś broni +Y — jak broń startowa).
local KLASA_KOWALA = { Warrior = "wojownik", Scout = "zwiadowca", Mage = "mag" }
-- agent Karola, 5.12 (panel admina, swiat/panel_admina): przymiarka admina — atrybut gracza PrzymiarkaAdmina
-- („id,id,…”, pisze go tylko serwer panelu) ZASTĘPUJE wygląd z ekwipunku: broń, tarcza i zbroja tylko z tej listy
-- („” = kot bez niczego, nawet bez broni startowej); brak atrybutu = zwykły wygląd. Zapis i ekwipunek bez zmian.
local function przymiarkaAdmina(gracz: Player?): string?
	local v = gracz and gracz:GetAttribute("PrzymiarkaAdmina")
	return if type(v) == "string" then v else nil
end
-- Paweł 6.12 („nie widzę tarczy, którą wykułem, na kocie”): broń i tarcza założone z kuźni (atrybut gracza
-- StrojKuzni_<klasa>, pisze go serwer kuźni) mają pierwszeństwo przed przedmiotem od kowala (StrojProba_<klasa>) —
-- tak samo jak w statystykach: egzemplarz kuźni zastępuje przedmiot kowala w swoim slocie.
local function napisyEkwipunku(gracz: Player?, klasa: string): { string }
	local przymiarka = przymiarkaAdmina(gracz)
	if przymiarka then
		return { przymiarka }
	end
	local k = KLASA_KOWALA[klasa]
	local t = {}
	if gracz and k then
		for _, n in ipairs({ "StrojKuzni_", "StrojProba_" }) do
			local v = gracz:GetAttribute(n .. k)
			if type(v) == "string" and v ~= "" then
				table.insert(t, v)
			end
		end
	end
	return t
end
local function akcesoriumEkwipunku(gracz: Player?, klasa: string, tarcza: boolean): Accessory?
	local bronie = RS:FindFirstChild("BronieKlas")
	if not bronie then
		return nil
	end
	for _, napis in ipairs(napisyEkwipunku(gracz, klasa)) do
		for id in string.gmatch(napis, "[^,]+") do
			local a = bronie:FindFirstChild(id)
			if a and a:IsA("Accessory") and (a:GetAttribute("Chwyt") == "tarcza") == tarcza then
				return a
			end
		end
	end
	return nil
end
local function bronZKowala(gracz: Player?, klasa: string): Accessory?
	return akcesoriumEkwipunku(gracz, klasa, false) -- tarcza: tarczaZKowala niżej
end
-- agent Karola, 3.12 (tarcze Wojownika, swiat/postacie/tarcze_gra.py): tarcza od kowala (slot OffHand) to Accessory z
-- BronieKlas z atrybutem Chwyt = "tarcza" i korektą chwytu kota (KotZaczep, KotPos, KotRot — układ biblioteki postaci, jak
-- akcesorium.kot w danych przymierzalni); leży na lewej łapie kota, więc idzie za klipami (wiwat, unik, ciosy)
local function tarczaZKowala(gracz: Player?, klasa: string): Accessory?
	return akcesoriumEkwipunku(gracz, klasa, true)
end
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
local function idBroni(gracz: Player, klasa: string): string
	local a = bronZKowala(gracz, klasa)
	return if a then a.Name else ""
end
local function modelBroni(a: Accessory): Model?
	local h = a:FindFirstChild("Handle")
	local z = h and (h:FindFirstChild("RightGripAttachment") or h:FindFirstChild("LeftGripAttachment"))
	if not (h and h:IsA("BasePart") and z and z:IsA("Attachment")) then
		return nil
	end
	local m = Instance.new("Model")
	m.Name = a.Name
	local hc = h:Clone()
	hc.Parent = m
	m.PrimaryPart = hc
	m.WorldPivot = hc.CFrame * z.CFrame -- pivot = środek chwytu (tak PivotTo niżej kładzie broń startową)
	return m
end

-- Paweł 29.11 („żeby [sety] były widoczne na tych kotkach”): strój na kocie. Bryły przedmiotów zna moduł
-- Shared.StrojeKota (propozycja; na razie zestawy Ucznia i Tropiciela); założone przedmioty to ten sam atrybut gracza
-- co broń u kowala (StrojProba_<klasa> = „id,id,…”), a do przymiarki w Studio atrybut gracza StrojKotaProba
-- (id przedmiotów albo nazwa zestawu: „uczen”, „tropiciel”). Przedmioty bez modelu na kota są pomijane.
local okStroje, StrojeKota = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("StrojeKota", 5))
end)
-- agent Karola, 2.12 (D-207 etap 3–4): zbroje i hełmy Wojownika oraz poprawione kocie nakrycia głowy (kaptury
-- Zwiadowcy, opaska) ubiera moduł pakietu przymierzalni Workspace/StrojeProba/Moduly/StrojeKotaWojownika — ten sam
-- format i to samo API co StrojeKota (moduł Pawła bez zmian). Przedmiot, który ten moduł zna, bierzemy z niego;
-- resztę z StrojeKota (po niej S.ukryjDodatkowo chowa włosy, których StrojeKota nie zna). Moduł szukany bez czekania;
-- gdy dojdzie później, znacznik „#w” w napisie stroju przebuduje kota.
-- agent Pawła, 3.12 (polecenie Karola: zbroje 3D z ikon): zbroje z gładkich siatek ubiera Shared.StrojeKotaSiatki
-- (wzory w ReplicatedStorage.ZbrojeKota); przedmiot, który ten moduł zna, bierzemy z niego w pierwszej kolejności.
-- Moduł szukany bez czekania (jak moduł Wojownika niżej): gdy go nie ma w miejscu, nic się nie opóźnia.
local strojeSiatki: any = nil
local function modulSiatek(): any
	if strojeSiatki == nil then
		local wspolne = RS:FindFirstChild("Shared")
		local ms = wspolne and wspolne:FindFirstChild("StrojeKotaSiatki")
		if ms and ms:IsA("ModuleScript") then
			local ok, w = pcall(require, ms)
			strojeSiatki = if ok and type(w) == "table" then w else false
		end
	end
	return strojeSiatki or nil
end
local strojeWojownika: any = nil
local function modulWojownika(): any
	if strojeWojownika == nil then
		local sp = workspace:FindFirstChild("StrojeProba")
		local moduly = sp and sp:FindFirstChild("Moduly")
		local m = moduly and moduly:FindFirstChild("StrojeKotaWojownika")
		if m and m:IsA("ModuleScript") then
			local ok, w = pcall(require, m)
			strojeWojownika = if ok and type(w) == "table" and type(w.przedmioty) == "table" then w else false
		end
	end
	return strojeWojownika or nil
end
local function napisStroju(gracz: Player?, klasa: string): string
	if not gracz then
		return ""
	end
	local przymiarka = przymiarkaAdmina(gracz) -- agent Karola, 5.12: przymiarka admina zamiast ekwipunku
	if przymiarka then
		return przymiarka .. ",#p" .. (if modulWojownika() then ",#w" else "")
	end
	local k = KLASA_KOWALA[klasa]
	local a = k and gracz:GetAttribute("StrojProba_" .. k)
	local b = gracz:GetAttribute("StrojKotaProba")
	-- Paweł 5.12 (Q166 b): zbroje gładkie wykute w kuźni — atrybut StrojKuzni_<klasa> pisze serwer kuźni
	local c = k and gracz:GetAttribute("StrojKuzni_" .. k)
	-- surowy napis (tani — liczony co klatkę do porównania); znane id wybiera dopiero ubierz
	return (if type(a) == "string" then a else "") .. "," .. (if type(b) == "string" then b else "")
		.. (if type(c) == "string" and c ~= "" then "," .. c else "")
		.. (if modulWojownika() then ",#w" else "")
end
local function ubierz(s: any, gracz: Player?, klasa: string, skala: number)
	s.stroj = napisStroju(gracz, klasa)
	local W = modulWojownika()
	local Z = modulSiatek()
	if not (okStroje or W or Z) or s.stroj == "" or s.stroj == "," then
		return
	end
	local ids = {}
	for id in string.gmatch(s.stroj, "[^,%s]+") do
		local zestaw = (Z and Z.zestaw(id)) or (W and W.zestaw(id)) or (okStroje and StrojeKota.zestawy[id])
		if zestaw then
			for _, cz in ipairs(zestaw) do
				table.insert(ids, cz)
			end
		else
			table.insert(ids, id)
		end
	end
	for _, id in ipairs(ids) do
		local nowe = {}
		if Z and Z.ma(id) then
			nowe = Z.zaloz(s.model, id, skala)
		elseif W and W.ma(id) then
			nowe = W.zaloz(s.model, id, skala)
		elseif okStroje and StrojeKota.przedmioty[id] then
			nowe = StrojeKota.zaloz(s.model, id, skala)
			if W then
				W.ukryjDodatkowo(s.model, id)
			end
		end
		for _, d in ipairs(nowe) do
			table.insert(s.czesci, d)
		end
	end
end

local function dajBron(s: any, klasa: string, gracz: Player?)
	local modele = RS:FindFirstChild("WyborKlasyModele")
	local wzor = modele and (modele:FindFirstChild("Weapon_" .. klasa .. "_Kot") or modele:FindFirstChild("Weapon_" .. klasa))
	local zKowala = bronZKowala(gracz, klasa) -- agent Karola, 27.11: założona broń z puli zamiast startowej
	local wlasna = zKowala and modelBroni(zKowala)
	s.bronId = if wlasna and zKowala then zKowala.Name else ""
	if przymiarkaAdmina(gracz) and not wlasna then
		return -- agent Karola, 5.12: przymiarka admina bez broni — kot bez broni (także bez startowej)
	end
	-- agent Karola, 5.12 wieczorem (Karol po pierwszym przejeździe: „stare dziwne modele w ręce — podstawowe”): bez
	-- założonej broni kot ma pustą łapkę, a nie prosty model z klocków (WyborKlasyModele.Weapon_<Klasa>_Kot zostaje
	-- tylko na ekranie wyboru klasy). Broń na start daje zestaw podstawowy kowala (gładki model z BronieKlas).
	if not wlasna then
		return
	end
	local zaczep = s.model:FindFirstChild("RightGripAttachment", true)
	if not ((wlasna or (wzor and wzor:IsA("Model"))) and zaczep and zaczep:IsA("Attachment")) then
		return
	end
	local b = wlasna or wzor:Clone()
	b.Name = "Bron"
	-- Paweł 26.11: broń niesiona prawie poziomo przed kotem, końcem lekko ku ziemi (nie pionowo jak kostur maga).
	-- Ustawiamy ją w pozie spoczynkowej (łapa zwisa): oś broni (+Y modelu) = przód kota pochylony w dół; kąt
	-- pochylenia najwyżej 15° i taki, żeby koniec broni nie wchodził w ziemię.
	local _, rozmiar = b:GetBoundingBox()
	local dlugosc = math.max(rozmiar.Y, 0.5)
	local nadZiemia = zaczep.WorldPosition.Y - (s.hrp.Position.Y - s.wys)
	local kat = math.clamp(math.asin(math.clamp((nadZiemia - 0.25) / dlugosc, -1, 1)), math.rad(4), math.rad(15))
	local przod, gora, prawo = s.hrp.CFrame.LookVector, s.hrp.CFrame.UpVector, s.hrp.CFrame.RightVector
	local osBroni = (przod * math.cos(kat) - gora * math.sin(kat)).Unit
	b:PivotTo(CFrame.fromMatrix(zaczep.WorldPosition, prawo, osBroni, prawo:Cross(osBroni)))
	local czesci = {}
	for _, d in ipairs(b:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.Massless = false, false, false, false, true
			-- agent Karola, 3.12: część efektu broni (Swiec_, planety) ma własny spaw RuchEfektu do uchwytu, który
			-- obraca klient efektów — drugi spaw do łapy by go zablokował
			if not d:FindFirstChild("RuchEfektu") then
				local w = Instance.new("WeldConstraint")
				w.Part0, w.Part1 = zaczep.Parent, d
				w.Parent = d
			end
			table.insert(czesci, d)
			table.insert(s.czesci, d)
		elseif d:IsA("Beam") or d:IsA("ParticleEmitter") or d:IsA("Trail") or d:IsA("Light") then
			-- agent Pawła, 14.12 (playtest #1): gumka procy i cięciwa łuku to Beamy, efekty legend to cząsteczki
			-- i światła — chowanie samej przezroczystości brył zostawiało w pustej łapie czerwone „V” gumki
			d:SetAttribute("KotRasyE0", d.Enabled)
			table.insert(czesci, d)
		end
	end
	b.Parent = s.model
	s.bron, s.bronCzesci = b, czesci
end

-- tarcza na lewej łapie kota: uchwyt (Handle z Swiec_*, które mają własny spaw RuchEfektu) kładziemy tak jak Ubieranie
-- (korekta w układzie biblioteki → układ Roblox: pos (−x, y, −z), kąty (−rx, ry, −rz); akcesorium wgrane z obrotem Y180)
local function dajTarcze(s: any, klasa: string, gracz: Player?)
	local a = tarczaZKowala(gracz, klasa)
	if not a then
		return
	end
	local uchwyt = a:FindFirstChild("Handle")
	local zaczepTarczy = uchwyt and uchwyt:FindFirstChild("LeftGripAttachment")
	local p, r = trzyLiczby(a:GetAttribute("KotPos")), trzyLiczby(a:GetAttribute("KotRot"))
	local cel = s.model:FindFirstChild(a:GetAttribute("KotZaczep") or "LeftGripAttachment", true)
	if not (p and r and uchwyt and uchwyt:IsA("BasePart") and zaczepTarczy and zaczepTarczy:IsA("Attachment") and cel
		and cel:IsA("Attachment") and cel.Parent and cel.Parent:IsA("BasePart")) then
		return
	end
	local korekta = CFrame.new(-p[1], p[2], -p[3]) * CFrame.fromOrientation(math.rad(-r[1]), math.rad(r[2]), math.rad(-r[3]))
	local h = uchwyt:Clone()
	h.Name = "Tarcza"
	for _, d in ipairs(h:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.Massless = false, false, false, false, true
			table.insert(s.czesci, d)
		elseif d:IsA("LuaSourceContainer") then
			d:Destroy()
		end
	end
	h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.Massless = false, false, false, false, true
	local czesc0: BasePart = cel.Parent
	local c0 = cel.CFrame * korekta * zaczepTarczy.CFrame:Inverse()
	-- agent Karola, 14.12.2026 (Karol: „Tarcza też jest źle trzymana” — zrzut: Wieko Beczki kantem przy biodrze, uchwyty
	-- na zewnątrz): korekta KotPos/KotRot jest z pozy walki (łapa wysunięta), a w świecie łapa wisi przy boku, więc tarcza
	-- obracała się kantem za kota. W świecie tarcza siedzi na zewnętrznej stronie lewego przedramienia: lico (−Z uchwytu)
	-- na zewnątrz i lekko do przodu, góra (+Y) wzdłuż przedramienia, uchwyty (+Z) przy łapie. Walka ma własny chwyt.
	-- agent Karola, 18.12.2026 (Karol po teście: „Tarcza powinna leżeć bliżej do ciała”): środek uchwytu leżał 0,28 grubości
	-- tarczy za powierzchnią przedramienia, więc lico wisiało 0,24–0,35 st. od łapy. Teraz kładziemy punkt chwytu modelu
	-- (LeftGripAttachment uchwytu = środek łapy, oś pasów) na osi przedramienia przy pięści (y = −0,50) i odsuwamy go o 0,12
	-- wzdłuż lica: pasy obejmują przedramię, lico 0,15–0,21 od łapy. Skręt −5° zamiast −15°, bo przy bliższej tarczy
	-- krawędź Parasola trafiała w ucho goblina w skoku. Liczby trzymać równo z tarcze_chwyt.SWIAT (swiat/postacie): kontrola
	-- klatek 24 tarcz na 7 rasach (kontrola --swiat) — ciało ≥ +0,01 (kolczyk goblina z Parasolem w skoku), chód ≥ +0,033
	-- i spoczynek ≥ +0,049 (kępka ogona goblina), bieg ≥ +0,10, spadanie ≥ +0,07.
	local przedramie = s.model:FindFirstChild("LeftLowerArm", true)
	if przedramie and przedramie:IsA("BasePart") then
		local osie = CFrame.fromMatrix(Vector3.zero, Vector3.new(0, 0, -1), Vector3.new(0, 1, 0), Vector3.new(1, 0, 0))
		local g = zaczepTarczy.Position
		czesc0 = przedramie
		c0 = CFrame.new(0, -0.50, 0) * CFrame.Angles(0, math.rad(-5), 0) * osie * CFrame.new(-g.X, -g.Y, -g.Z - 0.12)
	end
	h.CFrame = czesc0.CFrame * c0
	local w = Instance.new("Weld")
	w.Name = "SpawTarczy"
	w.Part0, w.Part1, w.C0 = czesc0, h, c0
	w.Parent = h
	h.Parent = s.model
	table.insert(s.czesci, h)
	s.tarczaId = a.Name
end

-- Karol 18.12 (zadanie: stare bronie zestawów): kołczan łuku na plecach kota. To część „Kolczan” akcesorium łuku w
-- BronieKlas (obok Handle — świat klonuje sam Handle) z zaczepem ZaczepKolczana i atrybutami KotKosc, KotZaczep, KotPos,
-- KotRot (układ biblioteki postaci, jak tarcza: pos (−x, y, −z), kąty (−rx, ry, −rz)). Łuk w świecie jest schowany
-- (D-244), a kołczan zostaje na plecach jak część stroju — widać, że kot nosi łuk.
local function dajKolczan(s: any, klasa: string, gracz: Player?)
	local a = bronZKowala(gracz, klasa)
	local k = a and a:FindFirstChild("Kolczan")
	local z = k and k:FindFirstChild("ZaczepKolczana")
	if not (k and k:IsA("BasePart") and z and z:IsA("Attachment")) then
		return
	end
	local p, r = trzyLiczby(k:GetAttribute("KotPos")), trzyLiczby(k:GetAttribute("KotRot"))
	local kosc = s.model:FindFirstChild(k:GetAttribute("KotKosc") or "UpperTorso")
	local cel = kosc and kosc:FindFirstChild(k:GetAttribute("KotZaczep") or "BodyBackAttachment")
	if not (p and r and kosc and kosc:IsA("BasePart") and cel and cel:IsA("Attachment")) then
		return
	end
	local korekta = CFrame.new(-p[1], p[2], -p[3]) * CFrame.fromOrientation(math.rad(-r[1]), math.rad(r[2]), math.rad(-r[3]))
	local c0 = cel.CFrame * korekta * z.CFrame:Inverse()
	local h = k:Clone()
	for _, d in ipairs(h:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("JointInstance") or d:IsA("WeldConstraint") then
			d:Destroy()
		end
	end
	h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.Massless = false, false, false, false, true
	h.CFrame = kosc.CFrame * c0
	local w = Instance.new("Weld")
	w.Name = "SpawKolczana"
	w.Part0, w.Part1, w.C0 = kosc, h, c0
	w.Parent = h
	h.Parent = s.model
	table.insert(s.czesci, h)
end

-- agent Karola, 11.12.2026 (Karol: „po założeniu / odłożeniu itemu jest lag”): każda zmiana stroju buduje kota od
-- nowa, a w Studio wzór rasy niesie AnimSaves (ok. 10 tys. obiektów Pose / Keyframe; w opublikowanej grze usuwa je
-- serwer — KotyKlatkiPorzadki). Kopia takiego wzoru i natychmiastowe usunięcie klatek w KlipyKota.nowy dawały przy
-- każdym założeniu i zdjęciu przedmiotu jedną klatkę ok. 200 ms zamiast 66 (pomiar 11.12; bez AnimSaves cała budowa
-- z pełną zbroją to 6–10 ms). Gdy klipy grają z danych, kopiujemy z lekkiego wzoru bez AnimSaves — raz na rasę.
local lekkieWzory: { [Model]: Model } = {}
local function lekkiWzor(wzor: Model): Model
	if not KlipyKota or not wzor:FindFirstChild("AnimSaves") then
		return wzor
	end
	local lekki = lekkieWzory[wzor]
	if not lekki then
		lekki = wzor:Clone()
		local klatki = lekki:FindFirstChild("AnimSaves")
		if klatki then
			klatki:Destroy()
		end
		lekkieWzory[wzor] = lekki
	end
	return lekki
end

local function zbuduj(gracz: Player, rasa: string, klasa: string, char: Model)
	usun(gracz)
	local wzor = folder:FindFirstChild("Race_" .. rasa)
	if not (wzor and wzor:IsA("Model")) then
		return nil
	end
	local m = lekkiWzor(wzor):Clone()
	m.Name = gracz.Name
	-- agent Karola, 3.12 (efekty broni Unique i legend, swiat/efekty_broni): czyj kot — pełne efekty tylko na własnym
	m:SetAttribute("WlascicielId", gracz.UserId)
	local skala = folder:GetAttribute("Skala") or 1
	if skala ~= 1 then
		m:ScaleTo(skala)
	end
	local hrp = m:FindFirstChild("HumanoidRootPart") :: BasePart
	local s = {
		model = m, hrp = hrp, czesci = {}, tory = {}, stawy = {}, rasa = rasa, klasa = klasa, char = char,
		wys = (wzor:GetAttribute("WysHRP") or 0.75) * skala, przezr = 0, stan = "", bronWidac = true,
		poprzPoz = nil, ostatnieChowanie = 0,
	}
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored = d == hrp
			d.CanCollide, d.CanQuery, d.CanTouch, d.Massless = false, false, false, true
			table.insert(s.czesci, d)
		elseif d:IsA("Motor6D") then
			s.stawy[d.Name] = d
		end
	end
	dajBron(s, klasa, gracz) -- w pozie spoczynkowej, zanim ruszą klipy
	dajTarcze(s, klasa, gracz) -- agent Karola, 3.12: tarcza Wojownika na lewej łapie
	dajKolczan(s, klasa, gracz) -- Karol 18.12 (zadanie: stare bronie zestawów): kołczan łuku na plecach
	ubierz(s, gracz, klasa, skala) -- strój na kocie (też w pozie spoczynkowej)
	m.Parent = lokalne
	if KlipyKota then
		-- agent Karola, 10.12.2026: klipy z danych (opis przy KlipyKota wyżej); Animatora wtedy nie tworzymy
		local odtwarzacz = KlipyKota.nowy(m)
		for _, nazwa in ipairs(KLIPY) do
			local t = odtwarzacz:tor(nazwa)
			if t then
				t.Looped = RUCH[nazwa] == true
				t.Priority = if nazwa == "idle" then Enum.AnimationPriority.Idle
					elseif RUCH[nazwa] then Enum.AnimationPriority.Movement
					else Enum.AnimationPriority.Action
				s.tory[nazwa] = t
			end
		end
	end
	local ac = m:FindFirstChildOfClass("AnimationController")
	local animator = not KlipyKota and ac and (ac:FindFirstChildOfClass("Animator") or Instance.new("Animator", ac))
	local saves = m:FindFirstChild("AnimSaves")
	if animator and saves then
		for _, nazwa in ipairs(KLIPY) do
			local ks = saves:FindFirstChild(nazwa)
			if ks and ks:IsA("KeyframeSequence") then
				if not idKlipu[nazwa] then
					local ok, id = pcall(function()
						return KSP:RegisterKeyframeSequence(ks)
					end)
					if ok then
						idKlipu[nazwa] = id
					else
						warn("[KotRasySwiat] klip " .. nazwa .. " nie dał się zarejestrować (poza Studio trzeba wgrać animacje): " .. tostring(id))
					end
				end
				if idKlipu[nazwa] then
					local a = Instance.new("Animation")
					a.AnimationId = idKlipu[nazwa]
					local t = animator:LoadAnimation(a)
					t.Looped = RUCH[nazwa] == true
					t.Priority = if nazwa == "idle" then Enum.AnimationPriority.Idle
						elseif RUCH[nazwa] then Enum.AnimationPriority.Movement
						else Enum.AnimationPriority.Action
					s.tory[nazwa] = t
				end
			end
		end
	end
	if s.tory.idle then
		s.tory.idle:Play(0)
	end
	schowajAwatara(char)
	koty[gracz] = s
	return s
end

------------------------------------------------------------ klatka
local function ustawStan(s: any, stan: string, tempo: number)
	if s.stan ~= stan then
		local stary = s.tory[s.stan]
		if stary and s.stan ~= "idle" then
			stary:Stop(0.14)
		end
		local nowy = s.tory[stan]
		if nowy and stan ~= "idle" then
			nowy:Play(if stan == "upadek" then 0.1 else 0.14)
		end
		s.stan = stan
	end
	local t = s.tory[stan]
	if t and stan ~= "idle" then
		if stan == "upadek" then
			-- nie w pętli: zatrzymaj na ostatniej klatce (kot leży do odrodzenia)
			if t.Length > 0 and t.TimePosition >= t.Length - 0.05 then
				t:AdjustSpeed(0)
			end
		else
			t:AdjustSpeed(tempo)
		end
	end
end

local function klatka(gracz: Player, s: any, dt: number)
	local char = s.char
	local chrp = char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char:FindFirstChildOfClass("Humanoid")
	if not (chrp and hum) then
		return
	end
	-- awatar: części dochodzą po czasie (akcesoria), więc co pół sekundy chowamy to, co doszło
	local teraz = os.clock()
	if teraz - s.ostatnieChowanie > 0.5 then
		s.ostatnieChowanie = teraz
		schowajAwatara(char)
	end
	-- kot stoi stopami w punkcie pod postacią i przyjmuje jej obrót (także gdy scenka obraca postać)
	s.hrp.CFrame = chrp.CFrame * CFrame.new(0, s.wys - hum.HipHeight - chrp.Size.Y / 2, 0)
	local dokrec = s.emotka and obrotEmotki(s, hum, dt)
	if dokrec then
		s.hrp.CFrame *= CFrame.Angles(0, math.rad(dokrec), 0)
	end
	-- znika razem z awatarem
	local glowa = char:FindFirstChild("Head")
	local x = if glowa and glowa:IsA("BasePart") then glowa.LocalTransparencyModifier else 0
	if math.abs(x - s.przezr) > 0.01 then
		s.przezr = x
		for _, p in ipairs(s.czesci) do
			p.LocalTransparencyModifier = x
		end
	end
	-- broń wyjęta albo schowana
	-- agent Karola, 5.12: w przymiarce admina broń zawsze w łapie (widać, co się przymierza)
	-- agent Karola, 7.12 (D-244, Karol i Paweł na sesji: „jak sobie bohater chodzi, to nie widać modelu w ręce… podczas
	-- walk widać normalnie broń”; Karol: „broń całkiem schowana”): w świecie broń nigdy nie jest w łapie — atrybutu
	-- BronWyjeta już nie słuchamy (slot „1” schowany niżej). Broń w walce zakłada moduł walki, tu bez zmian.
	local wyjeta = przymiarkaAdmina(gracz) ~= nil
	if s.bronCzesci and wyjeta ~= s.bronWidac then
		s.bronWidac = wyjeta
		for _, p in ipairs(s.bronCzesci) do
			if p:IsA("BasePart") then
				p.Transparency = if wyjeta then (p:GetAttribute("KotRasyT0") or 0) else 1
			else
				(p :: any).Enabled = wyjeta and p:GetAttribute("KotRasyE0") ~= false
			end
		end
	end
	-- skrypt przejął awatara (jego Animate jest wyłączony — scenka kłódki): kot powtarza pozę stawów awatara
	local animate = char:FindFirstChild("Animate")
	s.przejety = gracz == player and animate ~= nil and animate:IsA("LocalScript") and animate.Disabled and hum.Health > 0
	s.zywy, s.wyjeta = hum.Health > 0, wyjeta
	if s.przejety then
		ustawStan(s, "idle", 1) -- pozy stawów przepisuje poAnimatorze()
		return
	end
	-- stan ruchu: prędkość z fizyki dla siebie, z przesunięcia dla innych graczy (ich prędkość nie zawsze dochodzi)
	local v = chrp.AssemblyLinearVelocity
	if gracz ~= player and s.poprzPoz and dt > 0 then
		local d = (chrp.Position - s.poprzPoz) / dt
		if d.Magnitude < 200 then
			v = v:Lerp(d, 0.5)
		end
	end
	s.poprzPoz = chrp.Position
	local predkosc = Vector3.new(v.X, 0, v.Z).Magnitude
	local stanH = hum:GetState()
	local wPowietrzu = hum.FloorMaterial == Enum.Material.Air or stanH == Enum.HumanoidStateType.Freefall
		or stanH == Enum.HumanoidStateType.Jumping
	if hum.Health <= 0 then
		ustawStan(s, "upadek", 1)
	elseif wPowietrzu then
		ustawStan(s, if v.Y > 3 then "skok" else "spadanie", 1)
	elseif predkosc > 9 then
		ustawStan(s, "bieg", math.clamp(predkosc / 16, 0.6, 1.6))
	elseif predkosc > 0.8 then
		ustawStan(s, "chod", math.clamp(predkosc / 4.5, 0.6, 2))
	else
		ustawStan(s, "idle", 1)
	end
	-- kurz spod łap: obłoczek przy każdym kroku biegu i większy przy lądowaniu
	local ziemia = s.hrp.Position.Y - s.wys
	if s.bylWPowietrzu and not wPowietrzu and s.przezr < 0.5 then
		for _ = 1, 4 do
			obloczek(Vector3.new(s.hrp.Position.X, ziemia, s.hrp.Position.Z), -s.hrp.CFrame.LookVector, 1.25)
		end
	end
	s.bylWPowietrzu, s.wPowietrzu = wPowietrzu, wPowietrzu
	if s.stan == "bieg" and s.przezr < 0.5 then
		s.kurzT = (s.kurzT or 0) - dt
		if s.kurzT <= 0 then
			s.kurzT = 0.2 / math.clamp(predkosc / 16, 0.6, 1.6)
			s.kurzLewa = not s.kurzLewa
			local stopa = s.model:FindFirstChild(if s.kurzLewa then "LeftFoot" else "RightFoot")
			local p = if stopa and stopa:IsA("BasePart") then stopa.Position else s.hrp.Position
			obloczek(Vector3.new(p.X, ziemia, p.Z), -s.hrp.CFrame.LookVector, 1)
		end
	end
end

-- Bieg ninja (Paweł 5.12.2026: „specjalna animacja biegu dla setu ninja… kotek będzie ręce tak do tyłu dawać”).
-- PROPOZYCJA: w komplecie 5 części Ninja Księżycowego Cienia, ze schowaną bronią, kot biegnie pochylony do przodu
-- z obiema łapami odrzuconymi prosto do tyłu. Obroty liczone z kierunków korzenia kota (nie z osi stawów), wpisywane
-- po Animatorze jak wymach prawej łapy niżej. Po biegu talia i szyja wracają do klipu.
local NINJA_LAPY, NINJA_POCHYL, NINJA_GLOWA = math.rad(62), math.rad(20), math.rad(13)
local NINJA_PROSTE = { "LeftElbow", "RightElbow", "LeftWrist", "RightWrist" }
local function obrotKu(staw: any, z: Vector3, ku: Vector3, kat: number): CFrame
	if not (staw and staw:IsA("Motor6D") and staw.Part0) then
		return CFrame.identity
	end
	local rama = staw.Part0.CFrame * staw.C0
	local os = rama:VectorToObjectSpace(z):Cross(rama:VectorToObjectSpace(ku))
	return if os.Magnitude > 1e-4 then CFrame.fromAxisAngle(os.Unit, kat) else CFrame.identity
end
local function nosiKompletNinja(s: any): boolean
	if s.kompletNinja == nil then
		local ile = 0
		for _ in string.gmatch(s.stroj or "", "unique_ninja_%a+") do
			ile += 1
		end
		-- „unique_ninja_zbroja” = cały zestaw naraz (przymiarka i próby)
		s.kompletNinja = ile >= 5 or string.find(s.stroj or "", "unique_ninja_zbroja", 1, true) ~= nil
	end
	return s.kompletNinja
end
local function biegNinja(s: any): boolean
	local wlacz = s.stan == "bieg" and not s.wPowietrzu and not s.wyjeta and not (s.akcja and s.akcja.IsPlaying)
		and nosiKompletNinja(s)
	local talia, szyja = s.stawy.Waist, s.stawy.Neck
	if not wlacz then
		if s.ninjaBiegnie then -- koniec biegu: oddaj talię i szyję klipom (te stawy nie w każdym klipie mają klucze)
			s.ninjaBiegnie = false
			if talia then
				talia.Transform = CFrame.identity
			end
			if szyja then
				szyja.Transform = CFrame.identity
			end
		end
		return false
	end
	s.ninjaBiegnie = true
	local cf = s.hrp.CFrame
	local fala = math.sin(os.clock() * 16) * math.rad(4)
	if talia then
		talia.Transform = obrotKu(talia, cf.UpVector, cf.LookVector, NINJA_POCHYL)
	end
	if szyja then
		szyja.Transform = obrotKu(szyja, cf.UpVector, -cf.LookVector, NINJA_GLOWA)
	end
	for i, nazwa in ipairs({ "LeftShoulder", "RightShoulder" }) do
		local staw = s.stawy[nazwa]
		if staw then
			staw.Transform = obrotKu(staw, -cf.UpVector, -cf.LookVector, NINJA_LAPY + (if i == 1 then fala else -fala))
		end
	end
	for _, nazwa in ipairs(NINJA_PROSTE) do
		if s.stawy[nazwa] then
			s.stawy[nazwa].Transform = CFrame.identity
		end
	end
	return true
end

-- Po Animatorze (PreSimulation): to, co tu wpiszemy w stawy, zostaje do narysowania klatki. Wpisane w pętli
-- renderowania byłoby nadpisane przez Animator jeszcze przed rysowaniem — dlatego prawa łapa stała w miejscu.
local function poAnimatorze(gracz: Player, s: any)
	if not s.zywy then
		return
	end
	if s.przejety then
		-- skrypt przejął awatara: kot powtarza pozę jego stawów (te same nazwy)
		for nazwa, staw in pairs(s.stawy) do
			local a = s.char:FindFirstChild(nazwa, true)
			if a and (a:IsA("Motor6D") or a:IsA("AnimationConstraint")) then
				staw.Transform = (a :: any).Transform
			end
		end
		return
	end
	if biegNinja(s) then
		return
	end
	if s.akcja and s.akcja.IsPlaying then
		return -- klip akcji (atak, czar, wiwat…) sam prowadzi prawą łapę
	end
	-- Prawa łapa (Paweł 26.11): klipy ruchu Kota-Maga trzymają ją nieruchomo w pozie „niosę kostur pionowo”.
	-- Tutaj pracuje jak lewa — w chodzie i biegu naprzemiennie, w locie lustrzanie — więc łapa (i broń w niej)
	-- kołysze się z krokiem. Z wyjętą bronią wymach jest mniejszy (0,6), żeby broń nie latała jak wahadło.
	local lewy, lokiec = s.stawy.LeftShoulder, s.stawy.LeftElbow
	if lewy and s.stawy.RightShoulder then
		local rx, ry, rz = lewy.Transform:ToEulerAnglesXYZ()
		local cel = if s.wPowietrzu then CFrame.Angles(rx, -ry, -rz) else CFrame.Angles(-rx, -ry, -rz)
		s.stawy.RightShoulder.Transform = if s.wyjeta then CFrame.identity:Lerp(cel, 0.6) else cel
	end
	if lokiec and s.stawy.RightElbow then
		local rx, ry, rz = lokiec.Transform:ToEulerAnglesXYZ()
		s.stawy.RightElbow.Transform = CFrame.Angles(rx, -ry, -rz)
	end
	if s.stawy.RightWrist then
		s.stawy.RightWrist.Transform = CFrame.identity
	end
end
RunService.PreSimulation:Connect(function()
	for gracz, s in pairs(koty) do
		poAnimatorze(gracz, s)
	end
end)

-- po animatorze i po pętlach skryptów, które przejmują awatara (np. scenka kłódki), żeby pozy z tej klatki były już policzone
RunService:BindToRenderStep("KotRasySwiat", Enum.RenderPriority.Last.Value + 2, function(dt)
	local wlaczone = folder:GetAttribute("Wlaczone") ~= false
	for _, gracz in ipairs(Players:GetPlayers()) do
		local rasa, klasa = gracz:GetAttribute("Race"), gracz:GetAttribute("Class")
		local char = gracz.Character
		local s = koty[gracz]
		if wlaczone and typeof(rasa) == "string" and typeof(klasa) == "string" and char and char.Parent
			and char:FindFirstChild("HumanoidRootPart") then
			if not s or s.rasa ~= rasa or s.klasa ~= klasa or s.char ~= char
				or s.bronId ~= idBroni(gracz, klasa) -- agent Karola, 27.11: zmiana broni u kowala
				or s.stroj ~= napisStroju(gracz, klasa) then -- Paweł 29.11: zmiana stroju na kocie
				s = zbuduj(gracz, rasa, klasa, char)
				if not s then
					koty[gracz] = nil
				end
			end
			if s then
				klatka(gracz, s, dt)
			end
		elseif s then
			usun(gracz)
		end
	end
end)
Players.PlayerRemoving:Connect(usun)

------------------------------------------------------------ slot broni „1”
local gui = Instance.new("ScreenGui")
gui.Name = "PasekBroni"
gui.ResetOnSpawn, gui.IgnoreGuiInset, gui.DisplayOrder, gui.Enabled = false, true, 4, false
local slot = Instance.new("ImageButton")
slot.Name = "Slot1"
slot.AnchorPoint, slot.Position = Vector2.new(0.5, 1), UDim2.new(0.5, 0, 1, -18)
slot.Size = UDim2.fromScale(0.07, 0.07)
-- ramka slotu z Higgsfield, dwa stany (assets/manifest.json: SlotBroni, SlotBroniAktywny; wgrane 26.11 po „tak” Pawła)
local SLOT_OBRAZ, SLOT_OBRAZ_AKTYWNY = "rbxassetid://121603960879005", "rbxassetid://98255064349130"
slot.BackgroundTransparency, slot.AutoButtonColor, slot.Image, slot.ScaleType = 1, false, SLOT_OBRAZ, Enum.ScaleType.Fit
local proporcje = Instance.new("UIAspectRatioConstraint")
proporcje.AspectRatio, proporcje.DominantAxis = 1, Enum.DominantAxis.Width
proporcje.Parent = slot
local minimum = Instance.new("UISizeConstraint")
minimum.MinSize, minimum.MaxSize = Vector2.new(64, 64), Vector2.new(108, 108)
minimum.Parent = slot
local rog = Instance.new("UICorner")
rog.CornerRadius = UDim.new(0.2, 0)
rog.Parent = slot
local ramka = Instance.new("UIStroke")
ramka.Thickness, ramka.Color, ramka.Enabled = 3, Color3.fromRGB(26, 20, 16), false -- ramkę rysuje obraz
ramka.Parent = slot
local ikona = Instance.new("ImageLabel")
ikona.Name = "Ikona"
ikona.BackgroundTransparency = 1
ikona.AnchorPoint, ikona.Position, ikona.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.53, 0.56), UDim2.fromScale(0.56, 0.56)
ikona.ScaleType = Enum.ScaleType.Fit
ikona.Parent = slot
local numer = Instance.new("TextLabel")
numer.Name = "Numer"
numer.Position, numer.Size = UDim2.fromScale(0.045, 0.035), UDim2.fromScale(0.26, 0.26) -- na złotej plakietce obrazu
numer.BackgroundTransparency, numer.TextColor3, numer.Text = 1, Color3.fromRGB(74, 46, 26), "1"
numer.FontFace, numer.TextScaled = Font.new("rbxasset://fonts/families/LuckiestGuy.json"), true
local numerRog = Instance.new("UICorner")
numerRog.CornerRadius = UDim.new(0.5, 0)
numerRog.Parent = numer
local numerRamka = Instance.new("UIStroke")
numerRamka.Thickness, numerRamka.Color, numerRamka.Enabled = 2, Color3.fromRGB(26, 20, 16), false
numerRamka.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
numerRamka.Parent = numer
numer.Parent = slot
local skalaSlotu = Instance.new("UIScale")
skalaSlotu.Parent = slot
slot.Parent = gui
gui.Parent = player:WaitForChild("PlayerGui")

local function rysujSlot()
	local wyjeta = player:GetAttribute("BronWyjeta") == true
	slot.Image = if wyjeta then SLOT_OBRAZ_AKTYWNY else SLOT_OBRAZ
	ikona.ImageTransparency = if wyjeta then 0 else 0.35
	local zKowala = bronZKowala(player, player:GetAttribute("Class") or "") -- agent Karola, 27.11
	-- 5.12: bez starej ikony broni startowej (Karol: „stare itemy”) — ikona założonej broni z puli albo pusty slot
	ikona.Image = (zKowala and zKowala:GetAttribute("Ikona")) or ""
end

local function przelacz()
	if not (gui.Enabled and bronEv) then
		return
	end
	bronEv:FireServer(player:GetAttribute("BronWyjeta") ~= true)
	skalaSlotu.Scale = 0.88
	TS:Create(skalaSlotu, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

slot.Activated:Connect(przelacz)
UIS.InputBegan:Connect(function(input, zajete)
	if not zajete and (input.KeyCode == Enum.KeyCode.One or input.KeyCode == Enum.KeyCode.KeypadOne) then
		przelacz()
	end
end)
player:GetAttributeChangedSignal("BronWyjeta"):Connect(rysujSlot)
player:GetAttributeChangedSignal("Class"):Connect(rysujSlot)
player.AttributeChanged:Connect(function(n) -- agent Karola, 27.11: broń założona u kowala
	if string.sub(n, 1, 11) == "StrojProba_" or string.sub(n, 1, 11) == "StrojKuzni_" then -- 6.12: także broń z kuźni
		rysujSlot()
	end
end)
rysujSlot()

-- Podgląd klipów Kota-Maga Karola na kocie gracza (Paweł 26.11: „żebym widział je na każdym modelu kotka”) — tylko
-- w Studio. Klipy są skopiowane do figur przy budowie; pliki Karola bez zmian. Widzi je tylko ten gracz.
if RunService:IsStudio() then
	local panel = Instance.new("Frame")
	panel.Name = "PodgladKlipow"
	panel.AnchorPoint, panel.Position = Vector2.new(1, 1), UDim2.new(1, -12, 1, -18)
	panel.Size = UDim2.fromOffset(132, #AKCJE * 24 + 30)
	panel.BackgroundColor3, panel.BackgroundTransparency, panel.BorderSizePixel = Color3.fromRGB(43, 33, 26), 0.15, 0
	local pr = Instance.new("UICorner")
	pr.CornerRadius = UDim.new(0, 8)
	pr.Parent = panel
	local tytul = Instance.new("TextLabel")
	tytul.BackgroundTransparency, tytul.Size, tytul.Position = 1, UDim2.new(1, 0, 0, 22), UDim2.fromOffset(0, 3)
	tytul.Font, tytul.TextSize, tytul.TextColor3, tytul.Text = Enum.Font.GothamBold, 12, Color3.fromRGB(255, 196, 64), "ANIMACJE (podgląd)"
	tytul.Parent = panel
	for i, nazwa in ipairs(AKCJE) do
		local b = Instance.new("TextButton")
		b.Name = nazwa
		b.Position, b.Size = UDim2.fromOffset(6, 26 + (i - 1) * 24), UDim2.new(1, -12, 0, 21)
		b.BackgroundColor3, b.BorderSizePixel = Color3.fromRGB(92, 62, 34), 0
		b.Font, b.TextSize, b.TextColor3, b.Text = Enum.Font.GothamMedium, 12, Color3.new(1, 1, 1), nazwa
		local br = Instance.new("UICorner")
		br.CornerRadius = UDim.new(0, 5)
		br.Parent = b
		b.Activated:Connect(function()
			local s = koty[player]
			local t = s and s.tory[nazwa]
			if not t then
				return
			end
			if s.akcja and s.akcja.IsPlaying then
				s.akcja:Stop(0.1)
			end
			t:Play(0.1)
			t:AdjustSpeed(1)
			s.akcja = t
		end)
		b.Parent = panel
	end
	panel.Parent = gui
	-- tryb nagrania (agent Karola, 3.12.2026, prośba okna marketingu): Workspace.NagranieMarketingu = true chowa listę,
	-- false przywraca — na żywo, bez restartu Play
	local function nagranie()
		panel.Visible = workspace:GetAttribute("NagranieMarketingu") ~= true
	end
	workspace:GetAttributeChangedSignal("NagranieMarketingu"):Connect(nagranie)
	nagranie()
end

-- slot widać wtedy, gdy gracz ma kota i widać zwykły HUD (nie przy wyborze klasy, w walce ani przy stole mistrza gier)
-- agent Karola, 7.12 (D-244): broni w świecie się nie wyjmuje, więc slotu „1” nie pokazujemy wcale (klawisz 1 też nic
-- nie robi — przelacz() sprawdza gui.Enabled). Kod slotu zostaje na wypadek powrotu wyjmowania broni.
local SLOT_BRONI_W_SWIECIE = false
task.spawn(function()
	while true do
		local hud = player.PlayerGui:FindFirstChild("HUD")
		gui.Enabled = SLOT_BRONI_W_SWIECIE and koty[player] ~= nil and hud ~= nil and hud:IsA("ScreenGui") and hud.Enabled
		task.wait(0.25)
	end
end)

-- Paweł 28.11 („wygląda to bardzo dobrze, zapisz”): lekki ciemny obrys własnego kota i własnego peta. Tylko u tego
-- gracza i tylko jego para — silnik rysuje naraz najwyżej 31 Highlightów, a gra ma ich już ponad 30 (sala wyboru
-- klasy, plansza mistrza gier), więc obrysy wszystkich graczy by się nie zmieściły. Z tego samego powodu kontury makiet
-- (MiasteczkoLowPolyPodglad, LasLowPolyPodglad) są włączone tylko wtedy, gdy kamera jest blisko nich.
-- Pet to model „Pet <id>” z lokalnych petów Karola (Workspace/PetyProba/PetyLokalne): dokładamy mu tylko obrys.
local TUSZ_KONTURU = Color3.fromRGB(46, 32, 34)
local MAKIETY = { MiasteczkoLowPolyPodglad = Vector3.new(976, 0, -500), LasLowPolyPodglad = Vector3.new(826, 0, -500) }
local function konturNa(m: Instance)
	if m:FindFirstChild("KonturGracza") then
		return
	end
	local h = Instance.new("Highlight")
	h.Name = "KonturGracza"
	h.FillTransparency, h.OutlineTransparency = 1, 0.25
	h.OutlineColor = TUSZ_KONTURU
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Parent = m
end
task.spawn(function()
	while true do
		local s = koty[player]
		if s and s.model and s.model.Parent then
			konturNa(s.model)
			local petyGra = workspace:FindFirstChild("PetyProba")
			local pety = petyGra and petyGra:FindFirstChild("PetyLokalne")
			local aktywny = player:GetAttribute("PetAktywny")
			if pety then
				local najblizszy, odl = nil, 40
				if type(aktywny) == "string" and aktywny ~= "" then
					local tu = s.model:GetPivot().Position
					for _, c in ipairs(pety:GetChildren()) do
						if c:IsA("Model") and c.Name == "Pet " .. aktywny then
							local d = (c:GetPivot().Position - tu).Magnitude
							if d < odl then
								najblizszy, odl = c, d
							end
						end
					end
				end
				for _, c in ipairs(pety:GetChildren()) do
					local h = c:FindFirstChild("KonturGracza")
					if h and c ~= najblizszy then
						h:Destroy()
					end
				end
				if najblizszy then
					konturNa(najblizszy)
				end
			end
		end
		local kam = workspace.CurrentCamera.CFrame.Position
		for nazwa, srodek in pairs(MAKIETY) do
			local k = workspace:FindFirstChild(nazwa)
			if k then
				local blisko = (Vector3.new(kam.X, 0, kam.Z) - srodek).Magnitude < 260
				for _, g in ipairs(k:GetChildren()) do
					local h = g:FindFirstChild("Kontur")
					if h and h:IsA("Highlight") and h.Enabled ~= blisko then
						h.Enabled = blisko
					end
				end
			end
		end
		task.wait(0.5)
	end
end)

-- agent Pawła, 4.12.2026 (prośba Pawła: „podczas animacji walk zbroja naszego kotka jak i bronie były widoczne na
-- modelu”): kot gracza w walce (aktor swiat/test_walki2 — model „<klasa>_lokalny” z atrybutami Lokalny, Rasa
-- i WlascicielId) dostaje tę samą zbroję co kot w świecie, tą samą funkcją `ubierz`. Broń i tarczę zakłada sam moduł
-- walki (Aktorzy.bronKowalaKota) — tu ich nie ruszamy. Skorupy obrysu brył, które zbroja schowała (włosy pod hełmem,
-- tułów pod kirysem), też znikają, inaczej czarny brzeg wystawałby spod zbroi. Moduł walki zostaje bez zmian.
local function ubierzAktoraWalki(m: Model)
	-- 1.01.2027: w pojedynku aktorem jest też kot drugiego gracza (WlascicielId = jego UserId) — jego zbroja, jego klasa
	local id = m:GetAttribute("WlascicielId")
	local kto = if type(id) == "number" then Players:GetPlayerByUserId(id) else nil
	if m:GetAttribute("ZbrojaWalki") ~= nil or not kto then
		return
	end
	local rasa, klasa = m:GetAttribute("Rasa"), kto:GetAttribute("Class")
	if type(rasa) ~= "string" or type(klasa) ~= "string" then
		return
	end
	m:SetAttribute("ZbrojaWalki", "")
	local skala = 1
	local wz = folder and folder:FindFirstChild("Race_" .. rasa)
	local a, b = m:FindFirstChild("UpperTorso", true), wz and wz:FindFirstChild("UpperTorso", true)
	if a and b and a:IsA("BasePart") and b:IsA("BasePart") and b.Size.Y > 0 then
		skala = a.Size.Y / b.Size.Y
	end
	local s = { model = m, czesci = {}, stroj = "" }
	local ok, blad = pcall(ubierz, s, kto, klasa, skala)
	if not ok then
		warn("[KotRasySwiat] kot w walce bez zbroi: " .. tostring(blad))
		return
	end
	m:SetAttribute("ZbrojaWalki", s.stroj)
	if #s.czesci > 0 then
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("BasePart") and d:GetAttribute("Obrys") ~= nil then
				local w = d:FindFirstChildOfClass("Weld")
				local c = w and w.Part0
				if c and c ~= d and c.Transparency >= 1 then
					d.Transparency = 1
				end
			end
		end
	end
end
workspace.DescendantAdded:Connect(function(d: Instance)
	if d:IsA("Model") and string.sub(d.Name, -8) == "_lokalny" and d:GetAttribute("Lokalny") == true then
		if d:GetAttribute("WlascicielId") ~= nil then
			ubierzAktoraWalki(d)
		else
			local pol: RBXScriptConnection? = nil
			pol = d:GetAttributeChangedSignal("WlascicielId"):Connect(function()
				if pol then
					pol:Disconnect()
				end
				ubierzAktoraWalki(d)
			end)
		end
	end
end)
