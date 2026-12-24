--[[
	KlientTeleportu — kliencka połowa „teleportu przez chmury” (Script, RunContext = Client, w kontenerze
	Workspace/TeleportChmury; wymaganie Karola z 16.11.2026, D-075 z doprecyzowaniem). Budowa: swiat/teleport_chmury/zbuduj.py.

	Bez okna mapy i bez HUD. Przebieg (czasy i liczby: krainy.json → Dane):
		A  wejście w chmury   — kamera wznosi się nad gracza przez kłęby chmur, zasłona chmur zamyka obraz;
		B  wyłonienie         — w bieli kamera przeskakuje nad makietę pasa (Makieta), chmury rozchodzą się;
		   wybór              — gracz dotyka / klika krainę na pasie (mysz: najechanie podświetla; klawiatura i pad:
		                        strzałki / krzyżak / gałka przesuwają złotą strzałkę, Enter / A wybiera); zamknięta
		                        kraina jest przyciemniona i z kłódką — dotknięcie nią potrząsa i nic więcej;
		                        rezygnacja: dotknięcie z dala od pasa, Backspace / B na padzie, menu (Esc);
		   punkt (D-175)      — 30.11.2026: gdy w wybranej krainie gracz ma otwarty choć jeden punkt poza Startem
		                        (doszedł tam kiedyś pieszo), kamera zbliża się do płytki, a na niej stoją chorągiewki:
		                        Start, strefy potworów i Strażnik (zamknięte — szare, z napisem); wybór jak przy
		                        krainach, Backspace / B / dotknięcie obok wraca do krain;
		C  zanurzenie         — kamera nurkuje ku wybranej krainie i znów wchodzi w chmury; w tym czasie serwer
		                        (SerwerTeleportu) sprawdza wybór, wczytuje okolicę celu i przenosi postać;
		D  opadanie           — z bieli kamera opada z góry na gracza w nowym miejscu i oddaje sterowanie.
	Klient niczego nie przenosi sam. Chmury to zwykłe kule z gładkiego plastiku tworzone lokalnie (w Camera), bez
	żadnych wgranych zasobów i bez elementów GUI na ekranie. Wspólnego oświetlenia (serwis oświetlenia) skrypt nie
	dotyka; lokalnie zmienia tylko: kamerę (typ, kąt widzenia, Focus), włączenie podpowiedzi (ProximityPromptService),
	postać (WalkSpeed, JumpPower, JumpHeight = 0, AutoRotate wyłączone; PlayerModule — jeśli miejsce go ma) i — gdy
	sterowanie.ukryj_gui — widoczność ekranów gry. Każda zmiana ma wpis
	w liście sprzątania, który wykonuje się przy KAŻDYM wyjściu: koniec, rezygnacja, błąd, śmierć postaci, usunięcie
	skryptu.

	Uchwyt dla przycisku TELEPORT (HUD Pawła), jedna linijka po stronie klienta:
		local t = workspace:FindFirstChild("TeleportChmury") if t then t.Otworz:Fire() end
	Dopóki sterowanie.sluchaj_hud = true, skrypt sam słucha ReplicatedStorage.HUDButtonPressed z nazwą „Teleport”
	(ten sam sygnał, którego używa EquipmentPanelClient), więc dziś przycisk działa bez zmian w plikach HUD.
	W Studio dodatkowo klawisz testowy (sterowanie.klawisz_testowy, domyślnie T).
	D-205 (1.12.2026): dopóki atrybut gracza TeleportOdblokowany (Dane.portal.atrybut_odblokowania) nie jest true,
	otwarcie nic nie robi poza napisem „Defeat the Grove Guardian to unlock the portal” (sygnał
	Sygnaly/KomunikatPortalu → KlientPortalu); przycisk HUD może czytać ten sam atrybut do wyszarzenia.
	Haczyk testowy: BindableFunction Sygnaly/SterowanieKlienta (polecenia w funkcji sterowanie na końcu pliku).
	Atrybut kontenera „Trwa” (tylko u tego klienta) mówi innym skryptom klienta, że przejście trwa.
]]
if not game:GetService("RunService"):IsStudio() then
	return
end

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local kontener = script.Parent
local Dane = require(kontener:WaitForChild("Dane"))
local zdalna = kontener:WaitForChild("Zdalne"):WaitForChild("Teleport") :: RemoteFunction
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sygnalTestowy = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieKlienta") :: BindableFunction
-- @/proby
local zdarzenieOtworz = kontener:WaitForChild("Otworz") :: BindableEvent
local gracz = Players.LocalPlayer

local PREFIKS = "[TeleportChmury] "
local K = Dane.kamera
local C = Dane.czasy
local CH = Dane.chmury
local M = Dane.makieta
local PK = Dane.punkty
local AKCJA = "TeleportChmuryWybor"

local function kolor(hex: string): Color3
	return Color3.fromHex(hex)
end

------------------------------------------------------------------ makieta (Persistent — przychodzi po dołączeniu)
local makieta: Model? = nil
local makietaPivot = CFrame.identity
type Kraina = { id: string, indeks: number, model: Model, baza: CFrame, x: number, czesci: { any }, tekstury: { any },
	klodka: { BasePart }, napis: TextLabel?, zamknieta: boolean, podniesienie: number, odmowaOd: number?,
	ostatnie: CFrame? }
local krainy: { Kraina } = {}
local krainaPoId: { [string]: Kraina } = {}
local wskaznik: Model? = nil
local wskaznikBaza = CFrame.identity
local pinezka: Model? = nil
local pinezkaBaza = CFrame.identity
local makietaGotowa = false

local function przygotujMakiete(): boolean
	if makietaGotowa then
		return true
	end
	local m = kontener:FindFirstChild("Makieta")
	if not m or not m:IsA("Model") then
		return false
	end
	local wymagane = m:GetAttribute("LiczbaCzesci")
	local jest = 0
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			jest += 1
		end
	end
	if type(wymagane) == "number" and jest < wymagane then
		return false
	end
	makieta = m
	makietaPivot = m:GetPivot()
	local folder = m:FindFirstChild("Krainy")
	for i, dk in Dane.krainy do
		local model = folder and folder:FindFirstChild(dk.id)
		if not model or not model:IsA("Model") then
			warn(PREFIKS .. "w makiecie brak krainy " .. dk.id)
			return false
		end
		local k: Kraina = { id = dk.id, indeks = i, model = model, baza = model:GetPivot(), x = M.srodki_x[i],
			czesci = {}, tekstury = {}, klodka = {}, napis = nil, zamknieta = not dk.od_poczatku, podniesienie = 0 }
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				if d:GetAttribute("Klodka") then
					table.insert(k.klodka, d)
				elseif typeof(d:GetAttribute("KolorJasny")) == "Color3" then
					table.insert(k.czesci, { czesc = d, jasny = d:GetAttribute("KolorJasny"), neon = d:GetAttribute("Neon") == true })
				end
			elseif d:IsA("Texture") and typeof(d:GetAttribute("KolorJasny")) == "Color3" then
				table.insert(k.tekstury, { tekstura = d, jasny = d:GetAttribute("KolorJasny") })
			elseif d:IsA("TextLabel") and d.Name == "Napis" then
				k.napis = d
			end
		end
		table.insert(krainy, k)
		krainaPoId[k.id] = k
	end
	wskaznik = m:FindFirstChild("Wskaznik") :: Model?
	pinezka = m:FindFirstChild("Pinezka") :: Model?
	if wskaznik then
		wskaznikBaza = makietaPivot:ToObjectSpace(wskaznik:GetPivot())
	end
	if pinezka then
		pinezkaBaza = makietaPivot:ToObjectSpace(pinezka:GetPivot())
	end
	makietaGotowa = true
	return true
end

local function ciemny(c: Color3): Color3
	local h, s, v = c:ToHSV()
	return Color3.fromHSV(h, s * M.przyciemnienie.nasycenie, v * M.przyciemnienie.jasnosc)
end

local function ustawZamkniecie(k: Kraina, zamknieta: boolean)
	k.zamknieta = zamknieta
	for _, w in k.czesci do
		w.czesc.Color = if zamknieta then ciemny(w.jasny) else w.jasny
		if w.neon then
			w.czesc.Material = if zamknieta then Enum.Material.SmoothPlastic else Enum.Material.Neon
		end
	end
	for _, w in k.tekstury do
		w.tekstura.Color3 = if zamknieta then ciemny(w.jasny) else w.jasny
	end
	for _, p in k.klodka do
		p.Transparency = if zamknieta then 0 else 1
	end
	if k.napis then
		k.napis.TextColor3 = kolor(if zamknieta then M.napis_kolor_zamkniety else M.napis_kolor)
	end
end

local function przesunPodzespol(model: Model?, baza: CFrame, x: number, dy: number)
	if model then
		model:PivotTo(makietaPivot * CFrame.new(x - M.srodki_x[1], dy, 0) * baza)
	end
end

------------------------------------------------------------------ stan przejścia (do testów i dla innych skryptów)
local trwa = false
local stan: any = { faza = "spoczynek" }
local ostatnie: any = nil
local bladTestowy: string? = nil
local pauzaTestowa: any = nil
local przerwanie: string? = nil
local sprzatanie: { () -> () } = {}
local klatki: { number } = {}
local wyborWynik: any = nil
local kursor = 1
local odmowy = 0
local wPozaWyboru = false
-- punkty w krainie (D-175): otwarte dla gracza wg serwera ({ [kraina] = { [punkt] = true } }) i stan wyboru punktu
local punktyOtwarte: { [string]: { [string]: boolean } } = {}
local wWyborzePunktu = false
local punktWynik: any = nil
local flagi: { any } = {}
local kursorPunktu = 1

local function poSobie(f: () -> ())
	table.insert(sprzatanie, f)
end

local function posprzataj()
	for i = #sprzatanie, 1, -1 do
		local f = sprzatanie[i]
		sprzatanie[i] = nil
		local ok, e = pcall(f)
		if not ok then
			warn(PREFIKS .. "sprzątanie: " .. tostring(e))
		end
	end
end

local function krok(): number
	local dt = RunService.RenderStepped:Wait()
	table.insert(klatki, dt)
	if przerwanie then
		error("PRZERWANE: " .. przerwanie, 0)
	end
	return dt
end

local function wygladz(a: number): number
	return a * a * (3 - 2 * a)
end
local function przedzial(a: number, od: number, doo: number): number
	return wygladz(math.clamp((a - od) / (doo - od), 0, 1))
end
local function wejscie(a: number): number
	return a * a
end
local function wyjscie(a: number): number
	return 1 - (1 - a) ^ 3
end
local function nurek(a: number): number
	return a * a * a
end

-- animacja jednej fazy: fn(alfa) co klatkę; pauza i błąd testowy tylko z haczyka
local function animuj(faza: string, czas: number, fn: (number) -> ())
	stan.faza = faza
	local t0 = os.clock()
	local pauza = 0
	while true do
		local a = math.clamp((os.clock() - t0 - pauza) / czas, 0, 1)
		if pauzaTestowa and pauzaTestowa.faza == faza and a >= pauzaTestowa.alfa then
			local p0 = os.clock()
			local ta = pauzaTestowa
			a = ta.alfa
			stan.pauza = faza .. " " .. tostring(a)
			while pauzaTestowa == ta do
				fn(a)
				krok()
			end
			if pauzaTestowa and pauzaTestowa.faza == faza and pauzaTestowa.alfa > a then
				-- następna pauza w tej samej fazie: przewijamy czas tak, by dalej liczyć od tej chwili
				pauza += os.clock() - p0
				stan.pauza = nil
				continue
			end
			stan.pauza = nil
			pauza += os.clock() - p0
		end
		if bladTestowy == faza and a >= 0.5 then
			bladTestowy = nil
			error("błąd testowy w fazie " .. faza, 0)
		end
		fn(a)
		if a >= 1 then
			break
		end
		krok()
	end
	stan.czasy[faza] = os.clock() - t0 - pauza
end

------------------------------------------------------------------ chmury (lokalne kule w Camera)
local folderLokalny: Folder? = nil
local zaslona: { { czesc: BasePart, u: number, v: number, g: number, f: number } } = {}
local kolumna: { BasePart } = {}
local losowe = Random.new()

local function lokalny(): Folder
	local kam = workspace.CurrentCamera
	if not folderLokalny or folderLokalny.Parent ~= kam then
		local f = Instance.new("Folder")
		f.Name = "TeleportChmuryLokalne"
		f.Parent = kam
		folderLokalny = f
	end
	return folderLokalny :: Folder
end

local function kula(srednica: number, c: Color3): BasePart
	local p = Instance.new("Part")
	p.Name = "Chmura"
	p.Shape = Enum.PartType.Ball
	p.Size = Vector3.new(srednica, srednica, srednica)
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Color = c
	p.Transparency = 1
	p.Parent = lokalny()
	return p
end

local TAN_BAZA = math.tan(math.rad(35)) -- zasłona liczona dla kąta 70°; przy innym kącie kule odsuwają się proporcjonalnie

local function zbudujZaslone()
	if #zaslona > 0 then
		return
	end
	local biel, cien = kolor(CH.kolor), kolor(CH.kolor_cienia)
	local g1, g2 = CH.zaslona_glebokosc[1], CH.zaslona_glebokosc[2]
	local n = 0
	local function warstwa(kol: number, wier: number, g: number, przes: number)
		for i = 1, kol do
			for j = 1, wier do
				n += 1
				local u = if kol > 1 then -0.9 + 1.8 * (i - 1) / (kol - 1) else 0
				local v = if wier > 1 then -0.75 + 1.5 * (j - 1) / (wier - 1) else 0
				local r = CH.zaslona_promien * g * TAN_BAZA * losowe:NextNumber(1.0, 1.15)
				local c = kula(2 * r, if n % 3 == 0 then cien else biel)
				table.insert(zaslona, { czesc = c, u = u * przes, v = v * przes, g = g, f = losowe:NextNumber(0, 6.28) })
			end
		end
	end
	warstwa(CH.zaslona_kolumny, CH.zaslona_wiersze, g1, 1)
	warstwa(CH.zaslona_kolumny - 1, CH.zaslona_wiersze - 1, g2, 0.76)
end

-- pokrycie 0 = kule poza kadrem i przezroczyste, 1 = obraz w całości zakryty
local function ustawZaslone(pokrycie: number)
	local kam = workspace.CurrentCamera
	local cf = kam.CFrame
	local vp = kam.ViewportSize
	local aspekt = math.max(vp.X, 1) / math.max(vp.Y, 1)
	local tanV = math.tan(math.rad(kam.FieldOfView / 2))
	local skala = TAN_BAZA / tanV
	local rozrzut = 1 + (1 - pokrycie) * 2.6
	local t = os.clock()
	local przezr = if pokrycie >= 0.97 then 0 else 1 - pokrycie ^ 0.8
	stan.pokrycie = pokrycie
	for _, w in zaslona do
		if pokrycie <= 0.001 then
			w.czesc.Transparency = 1
			continue
		end
		local g = w.g * skala
		local polV = g * tanV
		local polH = polV * aspekt
		local u = w.u + 0.035 * math.sin(t * 1.3 + w.f)
		local v = w.v + 0.035 * math.cos(t * 1.1 + w.f * 1.7)
		w.czesc.Transparency = przezr
		w.czesc.CFrame = cf * CFrame.new(u * polH * rozrzut, v * polV * rozrzut, -g)
	end
end

local function kolumnaChmur(srodek: Vector3)
	for _, p in kolumna do
		p:Destroy()
	end
	table.clear(kolumna)
	local biel, cien = kolor(CH.kolor), kolor(CH.kolor_cienia)
	for i = 1, CH.kolumna_liczba do
		local d = losowe:NextNumber(CH.kolumna_rozmiar[1], CH.kolumna_rozmiar[2])
		local a = losowe:NextNumber(0, math.pi * 2)
		local r = losowe:NextNumber(CH.kolumna_odleglosc[1], CH.kolumna_odleglosc[2])
		local h = CH.kolumna_wysokosc[1] + (CH.kolumna_wysokosc[2] - CH.kolumna_wysokosc[1]) * (i - 1) / math.max(CH.kolumna_liczba - 1, 1)
		local c = kula(d, if i % 4 == 0 then cien else biel)
		c.Transparency = CH.kolumna_przezroczystosc
		c.Position = srodek + Vector3.new(math.cos(a) * r, h, math.sin(a) * r)
		table.insert(kolumna, c)
	end
end

local function usunKolumne()
	for _, p in kolumna do
		p:Destroy()
	end
	table.clear(kolumna)
end

local function zanikKolumny(x: number)
	for _, p in kolumna do
		p.Transparency = CH.kolumna_przezroczystosc + (1 - CH.kolumna_przezroczystosc) * x
	end
end

------------------------------------------------------------------ kamera
local function plaski(v: Vector3): Vector3
	local f = Vector3.new(v.X, 0, v.Z)
	return if f.Magnitude > 1e-3 then f.Unit else Vector3.new(0, 0, -1)
end

local function pozaWidoku(): (CFrame, number)
	local kam = workspace.CurrentCamera
	local vp = kam.ViewportSize
	local aspekt = math.max(vp.X, 1) / math.max(vp.Y, 1)
	local tanH = math.tan(math.rad(K.fov_makiety / 2)) * aspekt
	local d = math.clamp(M.polowa_dlugosci * (1 + K.margines) / tanH, K.min_odleglosc, K.max_odleglosc)
	local nach = math.rad(K.nachylenie_stopnie)
	local cel = Vector3.new(K.cel[1], K.cel[2], K.cel[3])
	local poz = cel + Vector3.new(0, math.sin(nach), math.cos(nach)) * d
	return makietaPivot * CFrame.lookAt(poz, cel), d
end

-- kamera i jej punkt skupienia: Roblox dociąga detale i światła wokół Camera.Focus (jak w ClassSelectClient),
-- więc przy dalekiej makiecie Focus musi być przy makiecie, a przy opadaniu — przy graczu
local function ustaw(cf: CFrame, fokus: Vector3)
	local kam = workspace.CurrentCamera
	kam.CFrame = cf
	kam.Focus = CFrame.new(fokus)
end

local function lokalnaPoza(poz: Vector3, cel: Vector3): CFrame
	return makietaPivot * CFrame.lookAt(poz, cel)
end

-- kamera nie wchodzi w dach, koronę drzewa ani ścianę: promień od głowy gracza do kamery; przy trafieniu kamera
-- staje tuż przed przeszkodą (prawie przezroczyste części, np. niewidzialne ściany, są pomijane)
local function odslon(cf: CFrame, fokus: Vector3, postac: Instance?): CFrame
	local kier = cf.Position - fokus
	if kier.Magnitude < 0.6 then
		return cf
	end
	local pomin: { Instance } = { lokalny() }
	if postac then
		table.insert(pomin, postac)
	end
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	for _ = 1, 6 do
		par.FilterDescendantsInstances = pomin
		local w = workspace:Raycast(fokus, kier, par)
		if not w then
			return cf
		end
		if w.Instance.Transparency >= 0.9 then
			table.insert(pomin, w.Instance)
		else
			return CFrame.new(fokus + kier.Unit * math.max(w.Distance - 1.2, 0.6)) * cf.Rotation
		end
	end
	return cf
end

------------------------------------------------------------------ wybór na makiecie
local podswietlenie: Highlight? = nil
local czasOdmowy = 0

local function krainaZCzesci(p: Instance?): Kraina?
	while p and p ~= makieta do
		local id = p:GetAttribute("Kraina")
		if type(id) == "string" and krainaPoId[id] then
			return krainaPoId[id]
		end
		p = p.Parent
	end
	return nil
end

local function krainaPodPunktem(punkt: Vector2): (Kraina?, boolean)
	local kam = workspace.CurrentCamera
	local promien = kam:ScreenPointToRay(punkt.X, punkt.Y)
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Include
	par.FilterDescendantsInstances = { (makieta :: Model):FindFirstChild("Krainy") :: Instance }
	local w = workspace:Raycast(promien.Origin, promien.Direction * 4000, par)
	if w then
		local k = krainaZCzesci(w.Instance)
		if k then
			return k, true
		end
	end
	-- nie trafił w klocek: najbliższa płytka na ekranie, jeśli dotknięcie jest blisko pasa
	local naj, odl = nil, math.huge
	local krokPx = 0
	local poprzedni: Vector3? = nil
	for _, k in krainy do
		local s = kam:WorldToScreenPoint((makietaPivot * CFrame.new(k.x, 0, 0)).Position)
		if poprzedni then
			krokPx = math.max(krokPx, (Vector2.new(s.X, s.Y) - Vector2.new(poprzedni.X, poprzedni.Y)).Magnitude)
		end
		poprzedni = s
		local d = (Vector2.new(s.X, s.Y) - punkt).Magnitude
		if d < odl then
			naj, odl = k, d
		end
	end
	if naj and odl <= krokPx * 0.75 then
		return naj, false
	end
	return nil, false
end

local function podswietl(k: Kraina?, odmowa: boolean?)
	if not podswietlenie then
		local h = Instance.new("Highlight")
		h.Name = "TeleportChmuryPodswietlenie"
		h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.FillColor = Color3.new(1, 1, 1)
		h.OutlineTransparency = 0
		podswietlenie = h
		poSobie(function()
			h:Destroy()
			podswietlenie = nil
		end)
	end
	local h = podswietlenie :: Highlight
	if not k then
		h.Adornee = nil
		h.Parent = nil
		return
	end
	h.OutlineColor = if odmowa then Color3.fromRGB(230, 57, 43) else Color3.fromRGB(242, 176, 48)
	-- bez wypełnienia przy zwykłym wskazaniu: wypełnienie Highlight bieliło też złotą strzałkę nad płytką
	h.FillColor = if odmowa then Color3.fromRGB(230, 57, 43) else Color3.new(1, 1, 1)
	h.FillTransparency = if odmowa then 0.75 else 1
	h.Adornee = k.model
	h.Parent = k.model
end

local function ustawKursor(i: number)
	kursor = math.clamp(i, 1, #krainy)
	stan.kursor = krainy[kursor].id
	podswietl(krainy[kursor], false)
end

local function odmowa(k: Kraina)
	odmowy += 1
	stan.odmowy = odmowy
	k.odmowaOd = os.clock()
	czasOdmowy = os.clock()
	podswietl(k, true)
end

local function potwierdz(k: Kraina)
	if not wPozaWyboru or wyborWynik then
		return
	end
	ustawKursor(k.indeks)
	if k.zamknieta then
		odmowa(k)
		return
	end
	wyborWynik = { id = k.id }
end

local function rezygnuj(powod: string)
	if wPozaWyboru and not wyborWynik then
		wyborWynik = { rezygnacja = powod }
	end
end

local function naDotyk(punkt: Vector2)
	if not wPozaWyboru then
		return
	end
	local k = krainaPodPunktem(punkt)
	if k then
		potwierdz(k)
	else
		rezygnuj("obok")
	end
end

local ostatniaStrzalka = { x = math.huge, dy = math.huge }

local function aktualizujMakiete(dt: number)
	local t = os.clock()
	for i, k in krainy do
		local cel = if i == kursor then M.podniesienie else 0
		k.podniesienie += (cel - k.podniesienie) * math.min(1, dt * 14)
		if math.abs(cel - k.podniesienie) < 0.02 then
			k.podniesienie = cel
		end
		local drganie = CFrame.identity
		if k.odmowaOd then
			local u = (t - k.odmowaOd) / C.odmowa_s
			if u >= 1 then
				k.odmowaOd = nil
			else
				local sila = (1 - u)
				drganie = CFrame.new(math.sin(u * 46) * 0.9 * sila, 0, 0) * CFrame.Angles(0, 0, math.sin(u * 38) * 0.05 * sila)
			end
		end
		-- PivotTo tylko przy zmianie (płytka stojąca w miejscu nie jest „ruchoma” dla oświetlenia)
		local cf = k.baza * CFrame.new(0, k.podniesienie, 0) * drganie
		if not k.ostatnie or k.odmowaOd or (cf.Position - k.ostatnie.Position).Magnitude > 1e-3 then
			k.ostatnie = cf
			k.model:PivotTo(cf)
		end
	end
	if czasOdmowy > 0 and t - czasOdmowy > C.odmowa_s then
		czasOdmowy = 0
		podswietl(krainy[kursor], false)
	end
	-- strzałka bez stałego kołysania: część przestawiana co klatkę dostaje w Play blade światło (zrzuty 17.11.2026),
	-- więc przesuwamy ją tylko wtedy, gdy zmienia się jej miejsce (zmiana wskazania, podniesienie płytki)
	local k = krainy[kursor]
	if k then
		local dy = math.floor(k.podniesienie * 20 + 0.5) / 20
		if k.x ~= ostatniaStrzalka.x or dy ~= ostatniaStrzalka.dy then
			ostatniaStrzalka.x, ostatniaStrzalka.dy = k.x, dy
			przesunPodzespol(wskaznik, wskaznikBaza, k.x, dy)
		end
	end
end

local function obecnaKraina(pozycja: Vector3): Kraina?
	for _, dk in Dane.krainy do
		for _, o in dk.obszary_xz do
			if pozycja.X >= o[1] and pozycja.X <= o[2] and pozycja.Z >= o[3] and pozycja.Z <= o[4] then
				return krainaPoId[dk.id]
			end
		end
	end
	return nil
end

-- klawiatura i pad: tylko w czasie wyboru (wiązanie z wysokim priorytetem, połyka też skok i ruch)
local ostatniaGalka = 0
local function akcjaWyboru(_: string, st: Enum.UserInputState, wej: InputObject): Enum.ContextActionResult
	local kc = wej.KeyCode
	if kc == Enum.KeyCode.Thumbstick1 then
		if st == Enum.UserInputState.Change and math.abs(wej.Position.X) > 0.6 and os.clock() - ostatniaGalka > C.gamepad_powtorka_s then
			ostatniaGalka = os.clock()
			ustawKursor(kursor + (if wej.Position.X > 0 then 1 else -1))
		end
		return Enum.ContextActionResult.Sink
	end
	if st ~= Enum.UserInputState.Begin then
		return Enum.ContextActionResult.Sink
	end
	if kc == Enum.KeyCode.Left or kc == Enum.KeyCode.A or kc == Enum.KeyCode.DPadLeft then
		ustawKursor(kursor - 1)
	elseif kc == Enum.KeyCode.Right or kc == Enum.KeyCode.D or kc == Enum.KeyCode.DPadRight then
		ustawKursor(kursor + 1)
	elseif kc == Enum.KeyCode.Return or kc == Enum.KeyCode.KeypadEnter or kc == Enum.KeyCode.ButtonA or kc == Enum.KeyCode.Space then
		potwierdz(krainy[kursor])
	elseif kc == Enum.KeyCode.ButtonB or kc == Enum.KeyCode.Backspace or kc == Enum.KeyCode.Escape then
		rezygnuj("klawisz")
	end
	return Enum.ContextActionResult.Sink
end

-- jedna linijka na dole ekranu w fazie wyboru: jak wybrać krainę i jak wrócić (przejście chowa inne ScreenGui
-- na starcie, więc ten tworzymy dopiero teraz i usuwamy zaraz po wyborze — także przy rezygnacji, błędzie i śmierci)
local function pokazPodpowiedzWyboru(teksty: any?): ScreenGui?
	local ekrany = gracz:FindFirstChildOfClass("PlayerGui")
	if not ekrany then
		return nil
	end
	local dotyk = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	local pad = UserInputService.GamepadEnabled and not dotyk
		and UserInputService:GetLastInputType().Name:find("Gamepad") ~= nil
	local tekst = "Click a realm, or pick with the arrow keys and Enter · Backspace: back"
	if dotyk then
		tekst = "Tap a realm to fly there · tap elsewhere to go back"
	elseif pad then
		tekst = "D-pad: pick a realm · A: fly · B: back"
	end
	if teksty then
		tekst = if dotyk then teksty.dotyk elseif pad then teksty.pad else teksty.mysz
	end
	local g = Instance.new("ScreenGui")
	g.Name = "TeleportChmuryPodpowiedz"
	g.ResetOnSpawn = false
	g.DisplayOrder = 5
	-- 16.12.2026 (Paweł: „wszystkie takie podpowiedzi … w naszym stylu”): granatowa pigułka Candy Sky z modułu CandyMale
	-- Pawła (StarterPlayerScripts.Client), ta sama co „PICK A LAND TO TRAVEL”; bez modułu zostaje dawny ciemny pasek
	local folderKlienta = gracz:FindFirstChild("PlayerScripts") and gracz.PlayerScripts:FindFirstChild("Client")
	local modulCandy = folderKlienta and folderKlienta:FindFirstChild("CandyMale")
	local okC, C = false, nil
	if modulCandy and modulCandy:IsA("ModuleScript") then
		okC, C = pcall(require, modulCandy)
	end
	if okC and type(C) == "table" and type(C.pigulka) == "function" then
		local px = if dotyk then 17 else 20
		local szer = game:GetService("TextService"):GetTextSize(tekst, px, Enum.Font.FredokaOne, Vector2.new(math.huge, 44)).X
		local pig = C.pigulka(g, "Granatowa", { Name = "Podpowiedz", AnchorPoint = Vector2.new(0.5, 1),
			Position = UDim2.new(0.5, 0, 1, -24), Size = UDim2.fromOffset(szer + 52, 46) })
		local l = Instance.new("TextLabel")
		l.Name = "Tekst"
		l.BackgroundTransparency = 1
		l.AnchorPoint = Vector2.new(0.5, 0.5)
		l.Position = UDim2.fromScale(0.5, 0.5)
		l.Size = UDim2.new(1, -40, 1, 0)
		l.Font = Enum.Font.FredokaOne
		l.TextSize = px
		l.TextColor3 = Color3.new(1, 1, 1)
		l.Text = tekst
		l.ZIndex = 2
		local o = Instance.new("UIStroke")
		o.Color = Color3.fromHex("14101A")
		o.Thickness = 1.5
		o.LineJoinMode = Enum.LineJoinMode.Round
		o.Parent = l
		l.Parent = pig
		g.Parent = ekrany
		return g
	end
	local napis = Instance.new("TextLabel")
	napis.Name = "Podpowiedz"
	napis.AnchorPoint = Vector2.new(0.5, 1)
	napis.Position = UDim2.new(0.5, 0, 1, -24)
	napis.Size = UDim2.fromOffset(0, 40)
	napis.AutomaticSize = Enum.AutomaticSize.X
	napis.BackgroundColor3 = kolor("1D1916")
	napis.BackgroundTransparency = 0.25
	napis.TextColor3 = kolor("FFF6E0")
	napis.Font = Enum.Font.GothamBold
	napis.TextSize = 20
	napis.Text = tekst
	local margines = Instance.new("UIPadding")
	margines.PaddingLeft = UDim.new(0, 18)
	margines.PaddingRight = UDim.new(0, 18)
	margines.Parent = napis
	local rog = Instance.new("UICorner")
	rog.CornerRadius = UDim.new(0.5, 0)
	rog.Parent = napis
	napis.Parent = g
	g.Parent = ekrany
	return g
end

local function wybierzKraine(): any
	wyborWynik = nil
	wPozaWyboru = true
	poSobie(function()
		wPozaWyboru = false
	end)
	ContextActionService:BindActionAtPriority(AKCJA, akcjaWyboru, false, Enum.ContextActionPriority.High.Value + 50,
		Enum.KeyCode.Left, Enum.KeyCode.Right, Enum.KeyCode.A, Enum.KeyCode.D, Enum.KeyCode.W, Enum.KeyCode.S,
		Enum.KeyCode.Up, Enum.KeyCode.Down, Enum.KeyCode.DPadLeft, Enum.KeyCode.DPadRight, Enum.KeyCode.Thumbstick1,
		Enum.KeyCode.Return, Enum.KeyCode.KeypadEnter, Enum.KeyCode.Space, Enum.KeyCode.ButtonA, Enum.KeyCode.ButtonB,
		Enum.KeyCode.Backspace, Enum.KeyCode.Escape)
	poSobie(function()
		ContextActionService:UnbindAction(AKCJA)
	end)
	local dotyk: { [InputObject]: { t: number, p: Vector2 } } = {}
	local polaczenia = {
		UserInputService.InputBegan:Connect(function(wej: InputObject, przetworzone: boolean)
			if przetworzone then
				return
			end
			local typ = wej.UserInputType
			if typ == Enum.UserInputType.Touch or typ == Enum.UserInputType.MouseButton1 then
				dotyk[wej] = { t = os.clock(), p = Vector2.new(wej.Position.X, wej.Position.Y) }
			end
		end),
		UserInputService.InputEnded:Connect(function(wej: InputObject)
			local d = dotyk[wej]
			if not d then
				return
			end
			dotyk[wej] = nil
			local p = Vector2.new(wej.Position.X, wej.Position.Y)
			if os.clock() - d.t <= C.dotyk_max_s and (p - d.p).Magnitude <= C.dotyk_max_px then
				naDotyk(p)
			end
		end),
		UserInputService.InputChanged:Connect(function(wej: InputObject)
			if wej.UserInputType == Enum.UserInputType.MouseMovement and czasOdmowy == 0 then
				local k = krainaPodPunktem(Vector2.new(wej.Position.X, wej.Position.Y))
				if k and k.indeks ~= kursor then
					ustawKursor(k.indeks)
				end
			end
		end),
		GuiService.MenuOpened:Connect(function()
			rezygnuj("menu")
		end),
	}
	poSobie(function()
		for _, p in polaczenia do
			p:Disconnect()
		end
	end)
	stan.faza = "wybor"
	stan.wyborOd = os.clock()
	local podpowiedz = pokazPodpowiedzWyboru()
	-- 24.12.2026 (Paweł): guziki Candy Sky pod płytkami i BACK są prawdziwymi przyciskami — nakładka
	-- (TeleportEtykietyClient) zgłasza kliknięcie zdarzeniem „Wybor” w tym ekranie (znika razem z nim)
	if podpowiedz then
		local guziki = Instance.new("BindableEvent")
		guziki.Name = "Wybor"
		guziki.Event:Connect(function(co: string, id: string?)
			local k = if id then krainaPoId[id] else nil
			if co == "wstecz" then
				rezygnuj("guzik")
			elseif k and co == "wybierz" then
				potwierdz(k)
			elseif k and co == "wskaz" and wPozaWyboru and not wyborWynik and czasOdmowy == 0 then
				ustawKursor(k.indeks)
			end
		end)
		guziki.Parent = podpowiedz
	end
	poSobie(function()
		if podpowiedz then
			podpowiedz:Destroy()
			podpowiedz = nil
		end
	end)
	local t0 = os.clock()
	while not wyborWynik do
		local dt = krok()
		local cf = pozaWidoku()
		local t = os.clock()
		local kol = math.rad(K.kolysanie_stopnie)
		ustaw(cf * CFrame.Angles(math.sin(t * 0.5) * kol, math.sin(t * 0.37) * kol, 0), makietaPivot.Position)
		aktualizujMakiete(dt)
		ustawZaslone(0)
		if os.clock() - t0 > C.limit_wyboru_s then
			wyborWynik = { rezygnacja = "czas" }
		end
	end
	wPozaWyboru = false
	ContextActionService:UnbindAction(AKCJA)
	if podpowiedz then
		podpowiedz:Destroy()
		podpowiedz = nil
	end
	stan.czasy.wybor = os.clock() - t0
	if wyborWynik.id then
		-- chwila na pokazanie wybranej krainy (podniesiona, ze złotą obwódką i strzałką)
		local tp = os.clock()
		while os.clock() - tp < C.pokaz_wyboru_s do
			local dt = krok()
			ustaw(pozaWidoku(), makietaPivot.Position)
			aktualizujMakiete(dt)
		end
	end
	return wyborWynik
end

------------------------------------------------------------------ wybór punktu w krainie (D-175, 30.11.2026)
local function daneKrainy(id: string): any
	for _, dk in Dane.krainy do
		if dk.id == id then
			return dk
		end
	end
	return nil
end

-- czy po wyborze krainy pokazać chorągiewki: kraina ma punkty, a gracz ma otwarty choć jeden poza Startem
local function maPunkty(id: string): boolean
	local dk = daneKrainy(id)
	local o = punktyOtwarte[id]
	if not dk or type(dk.punkty) ~= "table" or not o then
		return false
	end
	for pid in o do
		if pid ~= "start" then
			return true
		end
	end
	return false
end

local function xFlagi(k: Kraina, p: any): number
	return k.x + (p.u - 0.5) * M.plytka[1] * PK.rozstaw
end

-- 1.12.2026 (sesja 30.11, D-206 — propozycja; Karol: zamiast flag mini-znaczniki potworów, Paweł: „mini-slime albo
-- mini-muchomorek”): figurka potwora punktu = zmniejszona kopia szablonu gatunku z ReplicatedStorage/<szablony krainy>
-- (te same modele co w walce; kopiują je serwery pasów w Play). Tylko obraz: zakotwiczona, bez kolizji, bez skryptów
-- i humanoida; punkt zamknięty = szara sylwetka. → model, wysokość figurki, przesunięcie od punktu na ziemi do osi
-- modelu (spód na ziemi, przodem ku kamerze makiety, lekko ku drodze) albo nil, gdy szablonu nie ma (zostaje chorągiewka).
local function miniPotwora(dk: any, p: any, otwarty: boolean): (Model?, number, CFrame)
	local ZN = PK.znaczniki
	local folder = if type(dk.szablony_potworow) == "string" then ReplicatedStorage:FindFirstChild(dk.szablony_potworow) else nil
	local wzor = if folder and type(p.gatunek) == "string" then folder:FindFirstChild(p.gatunek) else nil
	if not (wzor and wzor:IsA("Model")) then
		return nil, 0, CFrame.identity
	end
	local m = wzor:Clone()
	m.Name = "Potwor"
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanTouch = false
			d.CanQuery = false
			d.CastShadow = false
			if not otwarty then
				d.Color = kolor(ZN.kolor_zamkniety)
				d.Material = Enum.Material.SmoothPlastic
				if d:IsA("MeshPart") then
					d.TextureID = ""
				end
			end
		elseif d:IsA("LuaSourceContainer") or d:IsA("Humanoid") or d:IsA("AnimationController") or d:IsA("Sound")
			or d:IsA("ParticleEmitter") or d:IsA("Light") or d:IsA("LayerCollector") or d:IsA("ProximityPrompt")
			or (not otwarty and (d:IsA("SurfaceAppearance") or d:IsA("Decal"))) then
			d:Destroy()
		end
	end
	local straznik = p.id == "straznik"
	local cel = if straznik then ZN.wysokosc_straznika else ZN.wysokosc
	local szer = if straznik then ZN.szerokosc_maks_straznika else ZN.szerokosc_maks
	local _, r = m:GetBoundingBox()
	m:ScaleTo(m:GetScale() * math.min(cel / math.max(r.Y, 0.1), szer / math.max(r.X, r.Z, 0.1)))
	local cf, r2 = m:GetBoundingBox()
	local c = m:GetPivot():PointToObjectSpace(cf.Position)
	local przes = CFrame.Angles(0, math.pi + math.rad(ZN.obrot_stopnie), 0) * CFrame.new(-c.X, r2.Y / 2 - c.Y, -c.Z)
	return m, r2.Y, przes
end

local function zbudujFlagi(k: Kraina)
	table.clear(flagi)
	local dk = daneKrainy(k.id)
	local folder = Instance.new("Folder")
	folder.Name = "TeleportChmuryFlagi"
	-- lokalnie w makiecie (instancje tworzone przez klienta zostają tylko u tego gracza)
	folder.Parent = makieta or lokalny()
	-- nazwy punktów: etykiety 2D przesuwane co klatkę nad chorągiewki (BillboardGui i SurfaceGui przy makiecie, daleko
	-- od postaci gracza, w Play się nie rysowały — próby 30.11.2026)
	local napisy = Instance.new("ScreenGui")
	napisy.Name = "TeleportChmuryNapisy"
	napisy.ResetOnSpawn = false
	napisy.IgnoreGuiInset = true
	napisy.DisplayOrder = 4
	napisy.Parent = gracz:FindFirstChildOfClass("PlayerGui")
	poSobie(function()
		folder:Destroy()
		napisy:Destroy()
		table.clear(flagi)
	end)
	for i, p in dk.punkty do
		local otwarty = punktyOtwarte[k.id] ~= nil and punktyOtwarte[k.id][p.id] == true
		local kolorFlagi = if not otwarty then kolor("8A857C")
			elseif p.id == "start" then kolor("F2F2E6")
			elseif p.id == "straznik" then kolor("E6392B")
			else kolor("F2B030")
		local model = Instance.new("Model")
		model.Name = p.id
		local function czesc(nazwa: string, rozmiar: Vector3, c: Color3, ksztalt: Enum.PartType?): BasePart
			local b = Instance.new("Part")
			b.Name = nazwa
			b.Size = rozmiar
			b.Color = c
			b.Material = Enum.Material.SmoothPlastic
			b.Anchored = true
			b.CanCollide = false
			b.CanQuery = true
			b.CanTouch = false
			b.CastShadow = false
			if ksztalt then
				b.Shape = ksztalt
			end
			b.Parent = model
			return b
		end
		-- strefa i Strażnik: figurka potwora na krążku w kolorze punktu; Start (bez potwora) i brak szablonu: chorągiewka
		local mini, wys, przes = nil, nil, nil
		if PK.znaczniki and p.gatunek then
			local okM, m, w, pr = pcall(miniPotwora, dk, p, otwarty)
			if okM and m then
				mini, wys, przes = m, w, pr
			elseif not okM then
				warn("[TeleportChmury] znacznik potwora " .. tostring(p.id) .. ": " .. tostring(m))
			end
		end
		local drzewce, plat, podstawa
		if mini then
			local d = PK.znaczniki.podstawa * (if p.id == "straznik" then 1.3 else 1)
			podstawa = czesc("Podstawa", Vector3.new(0.3, d, d), kolorFlagi, Enum.PartType.Cylinder)
			mini.Parent = model -- położenie nadaje ustawFlagi (zaraz po budowie)
		else
			local H = PK.flaga_wysokosc
			drzewce = czesc("Drzewce", Vector3.new(H, 0.35, 0.35), kolor("3B2A20"), Enum.PartType.Cylinder)
			plat = czesc("Plat", Vector3.new(2.6, 1.7, 0.18), kolorFlagi)
			podstawa = czesc("Podstawa", Vector3.new(0.5, 1.6, 1.6), kolor("2E2022"), Enum.PartType.Cylinder)
		end
		local napis = Instance.new("TextLabel")
		napis.Name = p.id
		napis.AnchorPoint = Vector2.new(0.5, 1)
		napis.Size = UDim2.fromOffset(0, 0)
		napis.AutomaticSize = Enum.AutomaticSize.XY
		napis.BackgroundColor3 = if otwarty then kolor("2E2022") else kolor("5E5A55")
		napis.BackgroundTransparency = 0.08
		napis.Font = Enum.Font.FredokaOne
		napis.TextSize = 18
		napis.TextColor3 = if otwarty then kolor("FFF6E0") else kolor("D9D3C8")
		napis.Text = if otwarty then p.nazwa else (p.nazwa .. " · " .. PK.napis_zamkniety)
		napis.Visible = false
		local odstep = Instance.new("UIPadding")
		odstep.PaddingLeft, odstep.PaddingRight = UDim.new(0, 9), UDim.new(0, 9)
		odstep.PaddingTop, odstep.PaddingBottom = UDim.new(0, 3), UDim.new(0, 3)
		odstep.Parent = napis
		local rog = Instance.new("UICorner")
		rog.CornerRadius = UDim.new(0, 8)
		rog.Parent = napis
		napis.Parent = napisy
		model.Parent = folder
		-- y: wysokość gruntu pod punktem na płytce (liczy zbuduj.py z części makiety; pomost Bagna 0,75 — 1.12.2026)
		local f = { id = p.id, punkt = p, model = model, drzewce = drzewce, plat = plat, podstawa = podstawa,
			mini = mini, wys = wys, przes = przes, srodek = Vector3.zero, y = if type(p.y) == "number" then p.y else 0,
			napis = napis, wyzej = i % 2 == 0, otwarty = otwarty, x = xFlagi(k, p), podniesienie = 0, odmowaOd = nil }
		table.insert(flagi, f)
	end
	local ile = 0
	for _, f in flagi do
		ile += if f.mini then 1 else 0
	end
	stan.miniPotwory = ile -- do próby: ile punktów ma figurkę potwora zamiast chorągiewki
end

local function ustawFlagi(k: Kraina, dt: number)
	local t = os.clock()
	for i, f in flagi do
		local cel = if i == kursorPunktu then 1.2 else 0
		f.podniesienie += (cel - f.podniesienie) * math.min(1, dt * 14)
		local drganie = 0
		if f.odmowaOd then
			local u = (t - f.odmowaOd) / C.odmowa_s
			if u >= 1 then
				f.odmowaOd = nil
			else
				drganie = math.sin(u * 46) * 0.5 * (1 - u)
			end
		end
		local baza = makietaPivot * CFrame.new(f.x + drganie, k.podniesienie + f.y + f.podniesienie, 0)
		local H = f.wys or PK.flaga_wysokosc
		if f.mini then
			-- figurka potwora na krążku (1.12.2026, D-206)
			f.podstawa.CFrame = baza * CFrame.new(0, 0.15, 0) * CFrame.Angles(0, 0, math.rad(90))
			f.mini:PivotTo(baza * CFrame.new(0, 0.3, 0) * f.przes)
			H += 0.3
		else
			f.podstawa.CFrame = baza * CFrame.new(0, 0.25, 0) * CFrame.Angles(0, 0, math.rad(90))
			f.drzewce.CFrame = baza * CFrame.new(0, H / 2, 0) * CFrame.Angles(0, 0, math.rad(90))
			f.plat.CFrame = baza * CFrame.new(1.4, H - 1, 0)
		end
		f.srodek = (baza * CFrame.new(0, H / 2, 0)).Position
		local wybrana = i == kursorPunktu
		-- etykieta nad chorągiewką; sąsiednie na przemian niżej i wyżej, żeby długie nazwy się nie zasłaniały
		local kam = workspace.CurrentCamera
		local rozmiar = math.clamp(math.floor(kam.ViewportSize.Y / 44), 13, 22)
		local v, widac = kam:WorldToViewportPoint((baza * CFrame.new(0, H + 0.4, 0)).Position)
		f.napis.Visible = widac
		f.napis.TextSize = rozmiar
		f.napis.Position = UDim2.fromOffset(v.X, v.Y - (if f.wyzej then rozmiar * 1.9 else 0))
		f.napis.ZIndex = if wybrana then 3 else 1
		f.napis.BackgroundColor3 = if not f.otwarty then kolor("5E5A55") elseif wybrana then kolor("F2B030") else kolor("2E2022")
		f.napis.TextColor3 = if not f.otwarty then kolor("D9D3C8") elseif wybrana then kolor("2E2022") else kolor("FFF6E0")
	end
end

local function flagaPodPunktem(punkt: Vector2): number?
	local kam = workspace.CurrentCamera
	local naj, odl = nil, math.huge
	for i, f in flagi do
		local s, widac = kam:WorldToScreenPoint(f.srodek)
		if widac then
			local d = (Vector2.new(s.X, s.Y) - punkt).Magnitude
			if d < odl then
				naj, odl = i, d
			end
		end
	end
	local prog = math.max(70, kam.ViewportSize.X / math.max(#flagi, 1) * 0.45)
	if naj and odl <= prog then
		return naj
	end
	return nil
end

local function potwierdzPunkt(i: number)
	if not wWyborzePunktu or punktWynik then
		return
	end
	kursorPunktu = math.clamp(i, 1, #flagi)
	local f = flagi[kursorPunktu]
	if not f.otwarty then
		odmowy += 1
		stan.odmowy = odmowy
		f.odmowaOd = os.clock()
		return
	end
	punktWynik = { punkt = f.id }
end

local function akcjaPunktu(_: string, st: Enum.UserInputState, wej: InputObject): Enum.ContextActionResult
	local kc = wej.KeyCode
	if kc == Enum.KeyCode.Thumbstick1 then
		if st == Enum.UserInputState.Change and math.abs(wej.Position.X) > 0.6 and os.clock() - ostatniaGalka > C.gamepad_powtorka_s then
			ostatniaGalka = os.clock()
			kursorPunktu = math.clamp(kursorPunktu + (if wej.Position.X > 0 then 1 else -1), 1, #flagi)
		end
		return Enum.ContextActionResult.Sink
	end
	if st ~= Enum.UserInputState.Begin then
		return Enum.ContextActionResult.Sink
	end
	if kc == Enum.KeyCode.Left or kc == Enum.KeyCode.A or kc == Enum.KeyCode.DPadLeft then
		kursorPunktu = math.clamp(kursorPunktu - 1, 1, #flagi)
	elseif kc == Enum.KeyCode.Right or kc == Enum.KeyCode.D or kc == Enum.KeyCode.DPadRight then
		kursorPunktu = math.clamp(kursorPunktu + 1, 1, #flagi)
	elseif kc == Enum.KeyCode.Return or kc == Enum.KeyCode.KeypadEnter or kc == Enum.KeyCode.ButtonA or kc == Enum.KeyCode.Space then
		potwierdzPunkt(kursorPunktu)
	elseif kc == Enum.KeyCode.ButtonB or kc == Enum.KeyCode.Backspace then
		punktWynik = punktWynik or { wroc = true }
	elseif kc == Enum.KeyCode.Escape then
		punktWynik = punktWynik or { rezygnacja = "klawisz" }
	end
	return Enum.ContextActionResult.Sink
end

local function pozaPunktu(k: Kraina): CFrame
	local kam = workspace.CurrentCamera
	local vp = kam.ViewportSize
	local aspekt = math.max(vp.X, 1) / math.max(vp.Y, 1)
	local szer = M.plytka[1] * PK.rozstaw / PK.kadr
	local d = math.max(szer / (2 * math.tan(math.rad(K.fov_makiety / 2)) * aspekt), 12)
	local nach = math.rad(PK.kamera_nachylenie_stopnie)
	-- kadr nad średnim gruntem punktów (pomost Bagna jest o 0,55 wyżej niż droga Lasu) — ten sam kadr w każdej krainie
	local grunt, n = 0, 0
	for _, f in flagi do
		grunt += f.y
		n += 1
	end
	local cel = Vector3.new(k.x, k.podniesienie + grunt / math.max(n, 1) + PK.flaga_wysokosc * 0.45, 0)
	local poz = cel + Vector3.new(0, math.sin(nach), math.cos(nach)) * d
	return lokalnaPoza(poz, cel)
end

-- → { punkt = id } | { wroc = true } | { rezygnacja = powód }
local function wybierzPunkt(k: Kraina): any
	punktWynik = nil
	wWyborzePunktu = true
	stan.faza = "wybor_punktu"
	stan.krainaPunktu = k.id
	zbudujFlagi(k)
	kursorPunktu = 1
	stan.flagi = #flagi
	local wlasne: { () -> () } = {}
	ContextActionService:BindActionAtPriority(AKCJA, akcjaPunktu, false, Enum.ContextActionPriority.High.Value + 50,
		Enum.KeyCode.Left, Enum.KeyCode.Right, Enum.KeyCode.A, Enum.KeyCode.D, Enum.KeyCode.W, Enum.KeyCode.S,
		Enum.KeyCode.Up, Enum.KeyCode.Down, Enum.KeyCode.DPadLeft, Enum.KeyCode.DPadRight, Enum.KeyCode.Thumbstick1,
		Enum.KeyCode.Return, Enum.KeyCode.KeypadEnter, Enum.KeyCode.Space, Enum.KeyCode.ButtonA, Enum.KeyCode.ButtonB,
		Enum.KeyCode.Backspace, Enum.KeyCode.Escape)
	table.insert(wlasne, function()
		ContextActionService:UnbindAction(AKCJA)
	end)
	local dotyk: { [InputObject]: { t: number, p: Vector2 } } = {}
	local polaczenia = {
		UserInputService.InputBegan:Connect(function(wej: InputObject, przetworzone: boolean)
			if przetworzone then
				return
			end
			local typ = wej.UserInputType
			if typ == Enum.UserInputType.Touch or typ == Enum.UserInputType.MouseButton1 then
				dotyk[wej] = { t = os.clock(), p = Vector2.new(wej.Position.X, wej.Position.Y) }
			end
		end),
		UserInputService.InputEnded:Connect(function(wej: InputObject)
			local d = dotyk[wej]
			if not d then
				return
			end
			dotyk[wej] = nil
			local p = Vector2.new(wej.Position.X, wej.Position.Y)
			if os.clock() - d.t <= C.dotyk_max_s and (p - d.p).Magnitude <= C.dotyk_max_px then
				local i = flagaPodPunktem(p)
				if i then
					potwierdzPunkt(i)
				else
					punktWynik = punktWynik or { wroc = true }
				end
			end
		end),
		UserInputService.InputChanged:Connect(function(wej: InputObject)
			if wej.UserInputType == Enum.UserInputType.MouseMovement then
				local i = flagaPodPunktem(Vector2.new(wej.Position.X, wej.Position.Y))
				if i then
					kursorPunktu = i
				end
			end
		end),
		GuiService.MenuOpened:Connect(function()
			punktWynik = punktWynik or { rezygnacja = "menu" }
		end),
	}
	table.insert(wlasne, function()
		for _, c in polaczenia do
			c:Disconnect()
		end
	end)
	local podpowiedz = pokazPodpowiedzWyboru({ mysz = PK.podpowiedz, dotyk = PK.podpowiedz_dotyk, pad = PK.podpowiedz_pad })
	table.insert(wlasne, function()
		if podpowiedz then
			podpowiedz:Destroy()
		end
	end)
	local function porzadek()
		for _, f in wlasne do
			f()
		end
		table.clear(wlasne)
		wWyborzePunktu = false
	end
	poSobie(porzadek)
	-- kamera zbliża się do płytki
	local kam = workspace.CurrentCamera
	local Cz = kam.CFrame
	animuj("P", PK.kamera_s, function(a)
		ustaw(Cz:Lerp(pozaPunktu(k), wygladz(a)), makietaPivot.Position)
		aktualizujMakiete(0)
		ustawFlagi(k, 1 / 60)
	end)
	stan.faza = "wybor_punktu"
	local t0 = os.clock()
	while not punktWynik do
		local dt = krok()
		ustaw(pozaPunktu(k), makietaPivot.Position)
		aktualizujMakiete(dt)
		ustawFlagi(k, dt)
		stan.kursorPunktu = flagi[kursorPunktu] and flagi[kursorPunktu].id or nil
		if os.clock() - t0 > C.limit_wyboru_s then
			punktWynik = { rezygnacja = "czas" }
		end
	end
	porzadek()
	local wynik = punktWynik
	stan.czasy.wyborPunktu = os.clock() - t0
	if wynik.wroc then
		-- kamera wraca nad pas krain; flagi znikają
		for _, f in flagi do
			f.model:Destroy()
			f.napis:Destroy()
		end
		table.clear(flagi)
		local Cw = kam.CFrame
		animuj("P", PK.kamera_s, function(a)
			ustaw(Cw:Lerp(pozaWidoku(), wygladz(a)), makietaPivot.Position)
			aktualizujMakiete(0)
		end)
	elseif wynik.punkt then
		local tp = os.clock()
		while os.clock() - tp < C.pokaz_wyboru_s do
			local dt = krok()
			ustaw(pozaPunktu(k), makietaPivot.Position)
			aktualizujMakiete(dt)
			ustawFlagi(k, dt)
		end
	end
	-- etykiety tylko w czasie wyboru: przy nurkowaniu i opadaniu nie zostają na ekranie (film 30.11.2026);
	-- chorągiewki 3D zostają, bo kamera nurkuje ku wybranej
	for _, f in flagi do
		f.napis:Destroy()
	end
	return wynik
end

------------------------------------------------------------------ jedno przejście
local function wyslij(polecenie: string, id: string?, punkt: string?): any
	local ok, w = pcall(function()
		return zdalna:InvokeServer(polecenie, id, punkt)
	end)
	if ok and type(w) == "table" then
		return w
	end
	return { ok = false, powod = "brak_odpowiedzi" }
end

local function sterowaniePostaci(): any
	-- bez czekania: w tym miejscu (16.11.2026) PlayerScripts nie ma PlayerModule
	local ps = gracz:FindFirstChildOfClass("PlayerScripts")
	local pm = ps and ps:FindFirstChild("PlayerModule")
	if not pm or not pm:IsA("ModuleScript") then
		return nil
	end
	local ok, s = pcall(function()
		return require(pm :: ModuleScript):GetControls()
	end)
	return if ok then s else nil
end

local function przebieg(zrodlo: string)
	local kam = workspace.CurrentCamera
	local postac = gracz.Character :: Model
	local humanoid = postac:FindFirstChildOfClass("Humanoid") :: Humanoid
	local korzen = postac:FindFirstChild("HumanoidRootPart") :: BasePart
	local t0 = os.clock()
	stan = { faza = "start", zrodlo = zrodlo, czasy = {}, start = t0 }
	przerwanie = nil
	table.clear(klatki)

	-- 1. blokady (każda z wpisem sprzątania)
	local zapis = { typ = kam.CameraType, podmiot = kam.CameraSubject, fov = kam.FieldOfView, cf = kam.CFrame,
		focus = kam.Focus }
	local start = korzen.Position
	local focusOff = zapis.focus.Position - start
	local odleglosc = math.max((zapis.cf.Position - zapis.focus.Position).Magnitude, 0.5)
	local pochylenie = math.asin(math.clamp(zapis.cf.LookVector.Y, -0.99, 0.99))
	local function pozaZa(k: BasePart, kierunek: Vector3): CFrame
		local f = k.Position + focusOff
		local p = plaski(kierunek)
		local patrz = p * math.cos(pochylenie) + Vector3.new(0, math.sin(pochylenie), 0)
		return CFrame.lookAt(f - patrz * odleglosc, f)
	end
	poSobie(function()
		-- kamera wraca za postać (bez skoku) i oddaje się modułowi kamery gracza
		local kk = workspace.CurrentCamera
		local pc = gracz.Character
		local h = pc and pc:FindFirstChildOfClass("Humanoid")
		local r = pc and pc:FindFirstChild("HumanoidRootPart")
		kk.FieldOfView = zapis.fov
		if r and r:IsA("BasePart") then
			local ruszyl = (r.Position - start).Magnitude > 20
			kk.CFrame = pozaZa(r, if ruszyl then r.CFrame.LookVector else zapis.cf.LookVector)
			kk.Focus = CFrame.new(r.Position + focusOff)
		end
		kk.CameraSubject = if h then h else zapis.podmiot
		kk.CameraType = if zapis.typ == Enum.CameraType.Scriptable then Enum.CameraType.Custom else zapis.typ
	end)
	kam.CameraType = Enum.CameraType.Scriptable

	-- postać stoi: lokalnie zero prędkości i skoku, bez obracania (klient symuluje własną postać, więc to wystarcza
	-- i działa też na telefonie i padzie); gdy miejsce ma PlayerModule, dodatkowo wyłączone sterowanie
	local zamroz = { ws = humanoid.WalkSpeed, jp = humanoid.JumpPower, jh = humanoid.JumpHeight, ar = humanoid.AutoRotate }
	humanoid.WalkSpeed = 0
	humanoid.JumpPower = 0
	humanoid.JumpHeight = 0
	humanoid.AutoRotate = false
	stan.sterowanieWylaczone = true
	poSobie(function()
		if humanoid.Parent then
			-- przywracamy tylko to, czego w międzyczasie nie zmienił nikt inny
			if humanoid.WalkSpeed == 0 then
				humanoid.WalkSpeed = zamroz.ws
			end
			if humanoid.JumpPower == 0 then
				humanoid.JumpPower = zamroz.jp
			end
			if humanoid.JumpHeight == 0 then
				humanoid.JumpHeight = zamroz.jh
			end
			humanoid.AutoRotate = zamroz.ar
		end
		stan.sterowanieWylaczone = false
	end)
	local sterowanie = sterowaniePostaci()
	if sterowanie then
		sterowanie:Disable()
		stan.playerModule = true
		poSobie(function()
			sterowanie:Enable()
		end)
	end
	local podpowiedzi = ProximityPromptService.Enabled
	ProximityPromptService.Enabled = false
	poSobie(function()
		ProximityPromptService.Enabled = podpowiedzi
	end)
	if Dane.sterowanie.ukryj_gui then
		local ukryte = {}
		for _, g in gracz:WaitForChild("PlayerGui"):GetChildren() do
			if g:IsA("ScreenGui") and g.Enabled then
				g.Enabled = false
				table.insert(ukryte, g)
			end
		end
		stan.ukryteGui = #ukryte
		poSobie(function()
			for _, g in ukryte do
				if g.Parent then
					g.Enabled = true
				end
			end
		end)
	end
	poSobie(function()
		for _, w in zaslona do
			w.czesc:Destroy()
		end
		table.clear(zaslona)
		usunKolumne()
		if folderLokalny then
			folderLokalny:Destroy()
			folderLokalny = nil
		end
	end)
	poSobie(function()
		-- makieta wraca do spoczynku (podniesienie, drganie, podświetlenie)
		for _, k in krainy do
			k.podniesienie = 0
			k.odmowaOd = nil
			k.model:PivotTo(k.baza)
			k.ostatnie = nil
		end
		ostatniaStrzalka.x, ostatniaStrzalka.dy = math.huge, math.huge
	end)
	local smierc = humanoid.Died:Connect(function()
		przerwanie = "śmierć postaci"
	end)
	local usuniecie = gracz.CharacterRemoving:Connect(function()
		przerwanie = "postać usunięta"
	end)
	poSobie(function()
		smierc:Disconnect()
		usuniecie:Disconnect()
	end)

	-- stan odblokowania od serwera (w tle, w czasie fazy A)
	local stanSerwera: any = nil
	task.spawn(function()
		stanSerwera = wyslij("stan")
	end)
	zbudujZaslone()

	-- A: wejście w chmury — kamera wznosi się pionowo znad swojego miejsca i obraca w dół na gracza
	stan.czasy.blokady = os.clock() - t0
	local C0 = kam.CFrame
	local gora = C0.Position + Vector3.new(0, K.wejscie_wysokosc, 0)
	local C1 = CFrame.lookAt(gora, start, plaski(C0.LookVector))
	local R0, R1 = C0.Rotation, C1.Rotation
	local glowa0 = start + focusOff
	kolumnaChmur(start)
	animuj("A", C.wejscie_s, function(a)
		local pos = C0.Position:Lerp(gora, wejscie(a))
		ustaw(odslon(CFrame.new(pos) * R0:Lerp(R1, przedzial(a, 0.0, 0.75)), glowa0, postac), start)
		ustawZaslone(przedzial(a, 0.45, 0.95))
	end)
	usunKolumne()

	-- przeskok w bieli: makieta z bieżącym stanem odblokowania
	local tb = os.clock()
	while stanSerwera == nil and os.clock() - tb < 1.5 do
		ustaw(C1, start)
		ustawZaslone(1)
		krok()
	end
	local otwarte = {}
	if stanSerwera and stanSerwera.ok and type(stanSerwera.odblokowane) == "table" then
		for _, id in stanSerwera.odblokowane do
			otwarte[id] = true
		end
	else
		for _, dk in Dane.krainy do
			otwarte[dk.id] = dk.od_poczatku
		end
		stan.uwaga = "brak stanu z serwera — makieta wg danych"
	end
	for _, k in krainy do
		ustawZamkniecie(k, not otwarte[k.id])
	end
	table.clear(punktyOtwarte)
	if stanSerwera and stanSerwera.ok and type(stanSerwera.punkty) == "table" then
		for kid, lista in stanSerwera.punkty do
			if type(kid) == "string" and type(lista) == "table" then
				local t = {}
				for _, pid in lista do
					if type(pid) == "string" then
						t[pid] = true
					end
				end
				punktyOtwarte[kid] = t
			end
		end
	end
	local tu = obecnaKraina(start)
	stan.obecna = tu and tu.id or nil
	if pinezka then
		if tu then
			przesunPodzespol(pinezka, pinezkaBaza, tu.x, 0)
		else
			przesunPodzespol(pinezka, pinezkaBaza, M.srodki_x[1], -400) -- poza kadrem (gracz poza krainami)
		end
	end
	ustawKursor(if tu then tu.indeks else 1)
	stan.czasy.przeskok = os.clock() - tb
	kam.FieldOfView = K.fov_makiety
	local Cv, d = pozaWidoku()
	local nach = math.rad(K.nachylenie_stopnie)
	local cel = Vector3.new(K.cel[1], K.cel[2], K.cel[3])
	local pozB = cel + Vector3.new(0, math.sin(nach), math.cos(nach)) * d + Vector3.new(0, K.wylonienie_od[1] * d, K.wylonienie_od[2] * d)
	local CB0 = lokalnaPoza(pozB, cel)
	ustaw(CB0, makietaPivot.Position)
	ustawZaslone(1)
	krok()

	-- B: wyłonienie pasa z chmur
	animuj("B", C.wylonienie_s, function(a)
		ustaw(CB0:Lerp(pozaWidoku(), wyjscie(a)), makietaPivot.Position)
		ustawZaslone(1 - przedzial(a, 0.0, 0.6))
		aktualizujMakiete(0)
	end)
	stan.czasy.doMakiety = os.clock() - t0

	-- wybór (krainy, a w krainie z otwartymi punktami — chorągiewki; „wróć” z chorągiewek wraca do krain)
	local wybor
	while true do
		wybor = wybierzKraine()
		if wybor.id and maPunkty(wybor.id) then
			local wp = wybierzPunkt(krainaPoId[wybor.id])
			if wp.wroc then
				continue
			elseif wp.rezygnacja then
				wybor = { rezygnacja = wp.rezygnacja }
			else
				wybor.punkt = wp.punkt
			end
		end
		break
	end
	local tw = os.clock()
	stan.wybor = wybor

	-- C: zanurzenie w chmury (serwer pracuje w tle)
	local odpowiedz: any = nil
	if wybor.id then
		task.spawn(function()
			odpowiedz = wyslij("przenies", wybor.id, wybor.punkt)
		end)
	end
	local CC0 = kam.CFrame
	local CC1
	if wybor.id then
		local k = krainaPoId[wybor.id]
		local x = k.x
		if wybor.punkt then
			for _, f in flagi do
				if f.id == wybor.punkt then
					x = f.x
				end
			end
		end
		CC1 = lokalnaPoza(Vector3.new(x + K.nurkowanie[1], K.nurkowanie[2], K.nurkowanie[3]), Vector3.new(x, 0, 0))
	else
		local _, dd = pozaWidoku()
		local p = cel + Vector3.new(0, math.sin(nach), math.cos(nach)) * dd + Vector3.new(0, K.odlot[1] * dd, K.odlot[2] * dd)
		CC1 = lokalnaPoza(p, cel)
	end
	animuj("C", C.zanurzenie_s, function(a)
		ustaw(CC0:Lerp(CC1, nurek(a)), makietaPivot.Position)
		ustawZaslone(przedzial(a, 0.4, 0.95))
		aktualizujMakiete(0)
	end)

	-- w bieli: czekamy na serwer (najwyżej limit) i na postać w punkcie przybycia
	local tc = os.clock()
	local function biel()
		ustaw(CC1, makietaPivot.Position)
		ustawZaslone(1)
		krok()
	end
	if wybor.id then
		while odpowiedz == nil and os.clock() - tc < C.limit_serwera_s do
			biel()
		end
		if odpowiedz and odpowiedz.powod == "za_szybko" and type(odpowiedz.zostalo) == "number" and odpowiedz.zostalo <= 5 then
			local tz = os.clock()
			while os.clock() - tz < odpowiedz.zostalo + 0.05 do
				biel()
			end
			odpowiedz = nil
			task.spawn(function()
				odpowiedz = wyslij("przenies", wybor.id, wybor.punkt)
			end)
			local tr = os.clock()
			while odpowiedz == nil and os.clock() - tr < C.limit_serwera_s do
				biel()
			end
		end
		stan.odpowiedz = odpowiedz and { ok = odpowiedz.ok, powod = odpowiedz.powod, zrodlo = odpowiedz.zrodlo,
			wczytanie = odpowiedz.wczytanie } or { ok = false, powod = "brak_odpowiedzi" }
		if odpowiedz and odpowiedz.ok and typeof(odpowiedz.punkt) == "Vector3" then
			local tp = os.clock()
			while os.clock() - tp < C.limit_przybycia_s and (korzen.Position - odpowiedz.punkt).Magnitude > 8 do
				biel()
			end
		end
	end
	while os.clock() - tc < C.biel_min_s do
		biel()
	end
	stan.czasy.czekanie = os.clock() - tc

	-- D: opadanie z góry na gracza
	kam.FieldOfView = zapis.fov
	for _, k in krainy do
		k.podniesienie = 0
		k.model:PivotTo(k.baza)
		k.ostatnie = nil
	end
	podswietl(nil)
	local przeniesiony = (korzen.Position - start).Magnitude > 20
	local kierunek = if przeniesiony then korzen.CFrame.LookVector else zapis.cf.LookVector
	-- kamera opada pionowo nad swoją końcową pozycją (za plecami gracza), patrząc w dół, a na końcu podnosi wzrok;
	-- odslon() trzyma ją przed dachem albo koroną drzewa, gdy coś wisi między nią a głową gracza
	local H = K.opadanie_wysokosc
	local CDk = pozaZa(korzen, kierunek)
	local RD0 = CFrame.lookAt(CDk.Position + Vector3.new(0, H, 0), korzen.Position, plaski(CDk.LookVector)).Rotation
	kolumnaChmur(korzen.Position)
	ustaw(CFrame.new(CDk.Position + Vector3.new(0, H, 0)) * RD0, korzen.Position)
	ustawZaslone(1)
	animuj("D", C.opadanie_s, function(a)
		local c1 = pozaZa(korzen, kierunek)
		local pos = c1.Position + Vector3.new(0, H * (1 - wyjscie(a)), 0)
		local cf = CFrame.new(pos) * RD0:Lerp(c1.Rotation, przedzial(a, 0.2, 1.0))
		ustaw(odslon(cf, korzen.Position + focusOff, postac), korzen.Position)
		ustawZaslone(1 - przedzial(a, 0.0, 0.45))
		zanikKolumny(przedzial(a, 0.3, 0.85))
	end)
	stan.czasy.poWyborze = os.clock() - tw
	stan.czasy.calosc = os.clock() - t0
	stan.przeniesiony = przeniesiony
end

local function statystykaKlatek(): any
	local n = #klatki
	if n == 0 then
		return { n = 0 }
	end
	local suma, maks = 0, 0
	local kopia = table.clone(klatki)
	for _, dt in kopia do
		suma += dt
		maks = math.max(maks, dt)
	end
	table.sort(kopia)
	local p95 = kopia[math.max(1, math.ceil(n * 0.95))]
	return { n = n, srednia_ms = suma / n * 1000, max_ms = maks * 1000, p95_ms = p95 * 1000,
		fps = n / math.max(suma, 1e-6) }
end

-- D-205 (1.12.2026): Teleport zablokowany do odblokowania portalu gemem — zamiast mapy napis (pokazuje KlientPortalu
-- po sygnale Sygnaly/KomunikatPortalu); serwer i tak odmawia przeniesienia
local PO = Dane.portal
local function zablokowany(): boolean
	return type(PO) == "table" and PO.wlaczony == true and gracz:GetAttribute(PO.atrybut_odblokowania) ~= true
end

local function komunikatPortalu(tekst: string)
	local sy = kontener:FindFirstChild("Sygnaly")
	local k = sy and sy:FindFirstChild("KomunikatPortalu")
	if k and k:IsA("BindableEvent") then
		k:Fire(tekst)
	end
end

local function mozna(): (boolean, string?)
	if trwa then
		return false, "trwa"
	end
	if zablokowany() then
		return false, "zablokowany"
	end
	if not przygotujMakiete() then
		return false, "makieta_niegotowa"
	end
	local postac = gracz.Character
	local humanoid = postac and postac:FindFirstChildOfClass("Humanoid")
	local korzen = postac and postac:FindFirstChild("HumanoidRootPart")
	if not postac or not humanoid or humanoid.Health <= 0 or not korzen then
		return false, "brak_postaci"
	end
	-- zakotwiczona postać (scenka albo przelot innego pakietu) — przeniesiona zostawała przyklejona w krainie
	-- (przegląd 30.11.2026; atrybut TreningAFK zniknął razem z treningiem, sesja główna 30.11.2026)
	if (korzen :: BasePart).Anchored then
		return false, "postac_zajeta"
	end
	local kam = workspace.CurrentCamera
	if not kam or kam.CameraType ~= Enum.CameraType.Custom or kam.CameraSubject ~= humanoid then
		return false, "kamera_zajeta" -- np. trwa walka albo inna scenka
	end
	return true, nil
end

-- 11.12.2026 (regresja całości): w Studio mniej więcej co drugi przebieg ok. 10 ms po oddaniu kamery (sprzątanie
-- w przebiegu) typ kamery wracał na Scriptable — bez ruchu kadru i bez żadnej scenki. Kamera stała za kotem aż do
-- pierwszej walki, a przelot krainy odmawiał („kamera”). Sprawcy nie znaleźliśmy (wszystkie przypisania CameraType
-- w skryptach miejsca sprawdzone podglądem i wyłączaniem), więc strażnik: przez STRAZ_S po przejściu, gdy kamera jest
-- Scriptable i przez CISZA_S stoi w jednym kadrze, a nie trzyma jej żadna znana scenka — oddajemy ją postaci.
local STRAZ_S, CISZA_S = 3, 0.3
local odtwarzaczWalki: any = nil

local function scenkaTrzymaKamere(kam: Camera): boolean
	if kam:GetAttribute("PrzelotPoBramie") ~= nil then
		return true -- scenka bramy przekazuje kamerę przelotowi krainy
	end
	local cb = workspace:FindFirstChild("CutscenkaBiomu")
	if cb and cb:GetAttribute("KlientTrwa") == true then
		return true -- przelot krainy (także czekanie za zasłoną na start od serwera)
	end
	-- Karol 18.12 (zadanie: otwarcie Pustyni, D-302): także PustyniaPasGra
	for _, n in { "LasPasGra", "BagnoPasGra", "DzunglaPasGra", "PustyniaPasGra" } do
		local k = workspace:FindFirstChild(n)
		if k and k:GetAttribute("KlientPrzelot") == true then
			return true
		end
	end
	if odtwarzaczWalki == nil then
		local tw = workspace:FindFirstChild("TestWalki2")
		local m = tw and tw:FindFirstChild("Moduly")
		local o = m and m:FindFirstChild("OdtwarzaczWalki2")
		if o and o:IsA("ModuleScript") then
			local ok, w = pcall(require, o)
			odtwarzaczWalki = if ok and type(w) == "table" then w else false
		end
	end
	if type(odtwarzaczWalki) == "table" and type(odtwarzaczWalki.czyTrwa) == "function" then
		local ok, w = pcall(odtwarzaczWalki.czyTrwa)
		if ok and w == true then
			return true
		end
	end
	return false
end

local function strazKamery()
	local kam = workspace.CurrentCamera
	if not kam or kam.CameraType ~= Enum.CameraType.Custom then
		return
	end
	local koniec = os.clock() + STRAZ_S
	local kadr: CFrame? = nil
	local odKiedy = 0
	while os.clock() < koniec and not trwa do
		RunService.Heartbeat:Wait()
		local k = workspace.CurrentCamera
		if k ~= kam then
			return
		end
		if k.CameraType == Enum.CameraType.Custom then
			kadr = nil
		elseif k.CameraType ~= Enum.CameraType.Scriptable or scenkaTrzymaKamere(k) then
			return -- kamerę wziął ktoś znany: nie nasza sprawa
		elseif kadr == nil then
			kadr, odKiedy = k.CFrame, os.clock()
		elseif (k.CFrame.Position - kadr.Position).Magnitude > 0.05 or k.CFrame.LookVector:Dot(kadr.LookVector) < 0.9999 then
			return -- ktoś nią rusza, więc ją trzyma
		elseif os.clock() - odKiedy >= CISZA_S then
			local pc = gracz.Character
			local h = pc and pc:FindFirstChildOfClass("Humanoid")
			k.CameraType = Enum.CameraType.Custom
			if h then
				k.CameraSubject = h
			end
			kontener:SetAttribute("StrazKamery", (tonumber(kontener:GetAttribute("StrazKamery")) or 0) + 1)
			print(PREFIKS .. "kamera bez właściciela po przejściu — oddana postaci")
			return
		end
	end
end

local function otworz(zrodlo: string): (boolean, string?)
	local ok, powod = mozna()
	if not ok then
		if powod == "zablokowany" then
			-- D-287 (Karol 16.12.2026, pytanie 222): gracz ma już gem z Lasu — napis prowadzi do gniazda w miasteczku
			local zGemem = gracz:GetAttribute(PO.atrybut_gemu) == true and type(PO.teksty.zablokowany_gem) == "string"
			komunikatPortalu(if zGemem then PO.teksty.zablokowany_gem else PO.teksty.zablokowany)
		elseif powod == "makieta_niegotowa" then -- Paweł 23.12.2026: dawniej cisza
			komunikatPortalu("The travel map is still loading. Try again in a moment.")
		elseif powod == "postac_zajeta" or powod == "kamera_zajeta" then
			komunikatPortalu("You can't travel right now. Try again in a moment.")
		end
		return false, powod
	end
	trwa = true
	kontener:SetAttribute("Trwa", true)
	task.spawn(function()
		local udane, blad = xpcall(przebieg, function(e)
			local s = tostring(e)
			if string.sub(s, 1, 11) == "PRZERWANE: " then
				return s -- zwykłe przerwanie (śmierć, reset, usunięta postać): bez śladu stosu
			end
			return s .. "\n" .. debug.traceback()
		end, zrodlo)
		posprzataj()
		stan.faza = "spoczynek"
		stan.klatki = statystykaKlatek()
		stan.wynik = if udane then (if stan.wybor and stan.wybor.id
			then "wybrano " .. stan.wybor.id .. (if stan.wybor.punkt then "/" .. stan.wybor.punkt else "") else "rezygnacja")
			else "błąd"
		if not udane then
			stan.blad = string.sub(tostring(blad), 1, 600)
			if string.sub(tostring(blad), 1, 11) == "PRZERWANE: " then
				print(PREFIKS .. "przejście przerwane (" .. string.sub(tostring(blad), 12) .. ") — posprzątane")
			else
				warn(PREFIKS .. "przejście przerwane: " .. tostring(blad))
			end
		end
		ostatnie = stan
		trwa = false
		kontener:SetAttribute("Trwa", false)
		strazKamery()
	end)
	return true, nil
end

------------------------------------------------------------------ wyzwalacze
zdarzenieOtworz.Event:Connect(function()
	otworz("otworz")
end)

if Dane.sterowanie.sluchaj_hud then
	task.spawn(function()
		local e = ReplicatedStorage:WaitForChild("HUDButtonPressed", 300)
		if e and e:IsA("BindableEvent") then
			e.Event:Connect(function(nazwa: any)
				if nazwa == Dane.sterowanie.nazwa_przycisku_hud then
					otworz("hud")
				end
			end)
		end
	end)
end

local klawisz: Enum.KeyCode? = nil
pcall(function()
	if type(Dane.sterowanie.klawisz_testowy) == "string" and Dane.sterowanie.klawisz_testowy ~= "" then
		klawisz = (Enum.KeyCode :: any)[Dane.sterowanie.klawisz_testowy]
	end
end)
UserInputService.InputBegan:Connect(function(wej: InputObject, przetworzone: boolean)
	if klawisz and not przetworzone and wej.KeyCode == klawisz and not UserInputService:GetFocusedTextBox() then
		otworz("klawisz")
	end
end)

script.Destroying:Connect(function()
	przerwanie = "skrypt usunięty"
	posprzataj()
end)

-- makieta przychodzi w tle (Persistent); przygotowanie od razu, gdy będzie
task.spawn(function()
	local t0 = os.clock()
	while not przygotujMakiete() and os.clock() - t0 < 120 do
		task.wait(0.5)
	end
	kontener:SetAttribute("KlientGotowy", makietaGotowa)
end)

------------------------------------------------------------------ haczyk testowy
local function kopiaStanu(s: any): any
	if type(s) ~= "table" then
		return s
	end
	local t = {}
	for k, v in s do
		if type(v) == "table" then
			t[k] = kopiaStanu(v)
		elseif typeof(v) == "Vector3" then
			t[k] = { v.X, v.Y, v.Z }
		elseif type(v) == "number" or type(v) == "string" or type(v) == "boolean" then
			t[k] = v
		end
	end
	return t
end

-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
sygnalTestowy.OnInvoke = function(polecenie: any, a: any, b: any): any
	local kam = workspace.CurrentCamera
	if polecenie == "stan" then
		local postac = gracz.Character
		local h = postac and postac:FindFirstChildOfClass("Humanoid")
		local r = postac and postac:FindFirstChild("HumanoidRootPart")
		local lokalne = 0
		if folderLokalny then
			lokalne = #folderLokalny:GetChildren()
		end
		local ukryte = 0
		for _, g in gracz.PlayerGui:GetChildren() do
			if g:IsA("ScreenGui") and not g.Enabled then
				ukryte += 1
			end
		end
		return kopiaStanu({
			trwa = trwa,
			zablokowany = zablokowany(),
			biezacy = stan,
			ostatnie = ostatnie,
			gotowa = makietaGotowa,
			kamera = kam.CameraType.Name,
			podmiotHumanoid = h ~= nil and kam.CameraSubject == h,
			fov = kam.FieldOfView,
			podpowiedzi = ProximityPromptService.Enabled,
			lokalne = lokalne,
			zaslona = #zaslona,
			ukryteGui = ukryte,
			wiazanie = next(ContextActionService:GetBoundActionInfo(AKCJA)) ~= nil,
			sprzatanie = #sprzatanie,
			pozycja = r and (r :: BasePart).Position or nil,
			kameraPoz = kam.CFrame.Position,
			zamkniete = (function()
				local t = {}
				for _, k in krainy do
					if k.zamknieta then
						table.insert(t, k.id)
					end
				end
				return t
			end)(),
		})
	elseif polecenie == "otworz" then
		local ok, powod = otworz("test")
		return { ok = ok, powod = powod }
	elseif polecenie == "wybierz" then
		local k = krainaPoId[a]
		if not k or not wPozaWyboru then
			return { ok = false, powod = "nie_w_wyborze" }
		end
		potwierdz(k)
		return { ok = true, zamknieta = k.zamknieta }
	elseif polecenie == "dotknij" then
		if type(a) ~= "number" or type(b) ~= "number" then
			return { ok = false }
		end
		local k, trafiony = krainaPodPunktem(Vector2.new(a, b))
		naDotyk(Vector2.new(a, b))
		return { ok = true, kraina = k and k.id or nil, trafiony = trafiony }
	elseif polecenie == "ekran" then
		local k = krainaPoId[a]
		if not k then
			return { ok = false }
		end
		local s, widac = kam:WorldToScreenPoint((makietaPivot * CFrame.new(k.x, 2, 0)).Position)
		local v, _ = kam:WorldToViewportPoint((makietaPivot * CFrame.new(k.x, 2, 0)).Position)
		local wstawka = GuiService:GetGuiInset()
		return { ok = true, x = s.X, y = s.Y, vx = v.X, vy = v.Y, widac = widac, vp = { kam.ViewportSize.X, kam.ViewportSize.Y },
			wstawka = { wstawka.X, wstawka.Y } }
	elseif polecenie == "kursor" then
		local k = krainaPoId[a]
		if k and wPozaWyboru then
			ustawKursor(k.indeks)
			return { ok = true }
		end
		return { ok = false }
	elseif polecenie == "rezygnuj" then
		if wWyborzePunktu then
			punktWynik = punktWynik or { rezygnacja = "test" }
			return { ok = true }
		end
		rezygnuj("test")
		return { ok = wPozaWyboru }
	elseif polecenie == "punkt" then
		-- w wyborze punktu: a = id punktu (wybór jak Enter na tej chorągiewce)
		if not wWyborzePunktu then
			return { ok = false, powod = "nie_w_wyborze_punktu" }
		end
		for i, f in flagi do
			if f.id == a then
				potwierdzPunkt(i)
				return { ok = true, otwarty = f.otwarty }
			end
		end
		return { ok = false, powod = "nieznany_punkt" }
	elseif polecenie == "wroc" then
		if not wWyborzePunktu then
			return { ok = false }
		end
		punktWynik = punktWynik or { wroc = true }
		return { ok = true }
	elseif polecenie == "flaga_ekran" then
		for _, f in flagi do
			if f.id == a then
				local sp, widac = kam:WorldToScreenPoint(f.srodek)
				return { ok = true, x = sp.X, y = sp.Y, widac = widac }
			end
		end
		return { ok = false }
	elseif polecenie == "blad" then
		bladTestowy = a
		return { ok = true }
	elseif polecenie == "pauza" then
		pauzaTestowa = if type(a) == "string" then { faza = a, alfa = tonumber(b) or 0.5 } else nil
		return { ok = true }
	elseif polecenie == "wznow" then
		pauzaTestowa = nil
		return { ok = true }
	end
	return { ok = false, powod = "nieznane_polecenie" }
end
-- @/proby
