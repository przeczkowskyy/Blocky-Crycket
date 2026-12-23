--!nonstrict
--[[ MULTI SELL w oknie ekwipunku (D-277, Paweł 15.12.2026): „dodajmy przycisk w EQ multi sell, po wciśnięciu go gracz
	zaznacza itemy do sprzedania, gdzie pojawia się na nich czerwony X, koło przycisku sumuje się ilość rybek, które gracz
	dostanie, i po wciśnięciu go ponownie itemy się sprzedadzą; dodaj też opcję cancel tego sprzedawania i niech po
	sprzedawaniu rybki lecą animacją do tego, gdzie jest napisana ich liczba w tym menu EQ, i się dodają płynnie, coś jak
	z diamentami w drzewku”.

	Pod plecakiem, po bokach strzałek stron:
	- lewa pigułka MULTI SELL — włącza tryb zaznaczania; w trybie staje się zieloną SELL, a nad nią naklejka z sumą Rybek;
	- prawa pigułka CANCEL (tylko w trybie) — wyłącza tryb bez sprzedaży.
	W trybie klik w przedmiot plecaka zaznacza go albo odznacza (czerwony X), przeciąganie i dwuklik są wyłączone.
	Sprzedać można egzemplarze kuźni i biżuterię, a od 16.12.2026 (Karol, D-292: „materiały też można sprzedać”,
	„dostałem item i nie mogę go sprzedać”) także składniki (cały stos naraz, przez serwer kuźni jako „skladnik:<id>”)
	i przedmioty kowala (z zapasami, Workspace/SklepProba/Zdalne/Sklep „sprzedaj”). Rzeczy założonych nie.
	Cenę każdej sztuki liczy serwer (pole cena egzemplarza, D-277 cennik B) — okno ją tylko sumuje; serwer i tak liczy
	wypłatę sam. Zaznaczenie trzyma uid, więc przetrwa zmianę strony i zakładki plecaka.

	Styk z serwerami: ReplicatedStorage.Kuznia / ReplicatedStorage.Bizuteria (RemoteFunction):
	InvokeServer("sprzedaj", uidy, true) → { ok, zloto, sprzedane = { uid }, odmowy = { [uid] = powod }, tekst? }.
	Gdy w zaznaczeniu jest Epic albo wyżej, SELL najpierw zmienia się w pomarańczowe CONFIRM (D-277), dopiero kolejne
	naciśnięcie sprzedaje.

	Użycie (EquipmentPanelClient): local S = SprzedazEQ.nowy({ panel, gui, sloty, get, isBag, renderAll, licznik })
	S.aktywny(), S.klik(slot) → true, gdy klik obsłużony; S.rysujSlot(slot, id) po każdym render(slot).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any -- Karol 17.12 (zadanie: napisy w EQ na telefonie, pytanie 246 a)
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any -- Karol 18.12 (zadanie: EQ na telefonie)
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local Stan = require(script.Parent:WaitForChild("EkwipunekStan")) :: any

local gracz = Players.LocalPlayer
local SRODEK = Vector2.new(0.5, 0.5)
local RYBKA = Kit.Menu.Rybka
local IKONA_X = Kit.Menu.Anuluj
local MAKS_NA_RAZ = 40

local TEKSTY_ODMOWY = {
	zalozony = "equipped",
	ostatnia_bron = "your last weapon",
	nie_masz = "already gone",
	potwierdz = "needs confirming",
	zajety = "busy, try again",
	poradnik = "after the tutorial", -- D-292
	nie_na_sprzedaz = "not for sale",
	za_szybko = "too fast, try again",
}

local M = {}

local function new(klasa: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(klasa)
	for k, v in pairs(props) do
		(o :: any)[k] = v
	end
	if parent then
		o.Parent = parent
	end
	return o
end

-- czy przedmiot da się sprzedać i przez który serwer
local function wlasciciel(id: string?): string?
	local d = id and Stan.definicja(id)
	if not d then
		return nil
	end
	if d.bizuteria then
		return "Bizuteria"
	end
	if d.egz ~= nil then
		return "Kuznia"
	end
	-- Karol 16.12 (D-292): składnik (stos) przez kuźnię, przedmiot kowala przez sklep kowala
	if d.skladnik and type(d.cenaSztuki) == "number" and type(d.skladnikId) == "string" then
		return "Skladnik"
	end
	if d.kowal and type(d.cena) == "number" and d.cena > 0 then
		return "Kowal"
	end
	return nil
end

local function cena(id: string): number
	local d = Stan.definicja(id)
	if not d then
		return 0
	end
	local c = d.cena
	if d.skladnik and type(d.cenaSztuki) == "number" then
		c = d.cenaSztuki * (d.ile or 1) -- cały stos (D-292)
	end
	if type(c) ~= "number" and type(d.egz) == "table" then
		c = d.egz.cena
	end
	return if type(c) == "number" then math.max(0, math.floor(c)) else 0
end

-- Epic i wyżej sprzedaje się dopiero po potwierdzeniu (D-277); serwer podaje flagę potwierdz na egzemplarzu (także broń
-- z zaklęciem, ocena S+, biżuteria z plusem) — bez niej okno sprawdza samą rzadkość
local WYSOKA = { epic = true, legendary = true, unique = true }
local function wysoka(id: string): boolean
	local d = Stan.definicja(id)
	local flaga = d and (if d.potwierdz ~= nil then d.potwierdz elseif type(d.egz) == "table" then d.egz.potwierdz else nil)
	if type(flaga) == "boolean" then
		return flaga
	end
	local r = d and (d.rzadkosc or (type(d.egz) == "table" and d.egz.rzadkosc))
	return WYSOKA[string.lower(tostring(r or ""))] == true
end

local function wolaj(nazwa: string, ...): any
	local f = RS:FindFirstChild(nazwa)
	if nazwa == "Kowal" then -- przedmioty kowala: sklep kowala w świecie (D-292)
		local k = workspace:FindFirstChild("SklepProba")
		local z = k and k:FindFirstChild("Zdalne")
		f = z and z:FindFirstChild("Sklep")
	end
	if not (f and f:IsA("RemoteFunction")) then
		return { ok = false, tekst = "Selling is closed right now." }
	end
	local w
	for _ = 1, 3 do
		local ok, r = pcall((f :: RemoteFunction).InvokeServer, f, ...)
		w = if ok and type(r) == "table" then r else { ok = false, tekst = "No answer. Try again." }
		if w.powod ~= "za_szybko" then
			break
		end
		task.wait(0.35)
	end
	return w
end

function M.nowy(o: { [string]: any })
	local panel: GuiObject = o.panel
	local gui: ScreenGui = o.gui
	local licznik: GuiObject? = o.licznik
	local zaznaczone: { [string]: boolean } = {}
	local aktywny = false
	local trwa = false
	local czekaNaPotwierdzenie = false

	-- przyciski pod plecakiem (piksele projektu panelu 1620 × 872, strzałki stron na środku między nimi)
	local sellBtn = Male.pigulka(panel, "Czerwona", { Name = "MultiSell", AnchorPoint = SRODEK, Position = UDim2.fromOffset(815, 738),
		Size = UDim2.fromOffset(144, 60), ZIndex = 8 }, "ImageButton")
	local sellLbl = Rama.napis(sellBtn, "MULTI SELL", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.84, 0.6),
		ZIndex = 10 }, 30, 2.5)
	Rama.sprezyna(sellBtn)
	local anulujBtn = Male.pigulka(panel, "Szara", { Name = "MultiSellCancel", AnchorPoint = SRODEK, Position = UDim2.fromOffset(1366, 738),
		Size = UDim2.fromOffset(144, 60), ZIndex = 8, Visible = false }, "ImageButton")
	local anulujLbl = Rama.napis(anulujBtn, "CANCEL", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.8, 0.6), ZIndex = 10 }, 30, 2.5)
	Rama.sprezyna(anulujBtn)
	-- naklejka z sumą nad SELL: rybka + „+1.2K”
	local suma = Male.pigulka(panel, "Biala", { Name = "MultiSellSuma", AnchorPoint = SRODEK, Position = UDim2.fromOffset(815, 682),
		Size = UDim2.fromOffset(144, 46), ZIndex = 8, Visible = false })
	new("ImageLabel", { BackgroundTransparency = 1, Image = RYBKA, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromScale(0.17, 0.5), Size = UDim2.fromScale(0.3, 1.1), ZIndex = 10 }, suma)
	local sumaLbl = Rama.napis(suma, "+0", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.6, 0.5), Size = UDim2.fromScale(0.66, 0.62),
		ZIndex = 10 }, 24, 2.5)
	local sumaSkala = new("UIScale", {}, suma)
	-- krótki komunikat nad przyciskami (odmowy, puste zaznaczenie)
	local info = Rama.napis(panel, "", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(1100, 682), Size = UDim2.fromOffset(400, 32),
		ZIndex = 12, Visible = false, TextColor3 = Color3.fromRGB(255, 226, 120) }, 24, 2.5)
	-- Karol 17.12 (zadanie: napisy w EQ na telefonie, pytanie 246 a): na telefonie większe przyciski i napisy.
	-- Karol 18.12 (zadanie: EQ na telefonie): okno EQ ma na Galaxy A06 skalę ok. 0,37, więc napisy ≥ 31 px projektu
	-- (≥ 11 px ekranu) o stałym rozmiarze (TextScaled ścinał MULTI SELL do 9 px), przyciski ≥ 90 px wysokości (≥ 32 px):
	-- MULTI SELL 190 × 90 (prawy brzeg przed strzałką strony — EQ przesuwa ją na telefonie o 32 px w prawo), CANCEL
	-- 164 × 90, naklejka sumy i komunikat nad nimi. Na komputerze bez zmian (OknoTelefon przywraca pierwotne wartości).
	local T = OknoTelefon.nowy()
	local telUklad = false
	local function ukladTelefonu()
		local tel = CandyOkno.telefon()
		if tel == telUklad then
			return
		end
		telUklad = tel
		T:przywroc()
		if tel then
			T.aktywny = true
			T:ustaw(sellBtn, { Size = UDim2.fromOffset(190, 90), Position = UDim2.fromOffset(818, 738) })
			T:napis(sellLbl, 34, 31, { Size = UDim2.fromOffset(170, 60) })
			T:ustaw(anulujBtn, { Size = UDim2.fromOffset(164, 90), Position = UDim2.fromOffset(1372, 738) })
			T:napis(anulujLbl, 34, 31, { Size = UDim2.fromOffset(144, 60) })
			T:ustaw(suma, { Size = UDim2.fromOffset(170, 56), Position = UDim2.fromOffset(818, 662) })
			T:napis(sumaLbl, 32, 31, { Size = UDim2.fromOffset(110, 44) })
			T:napis(info, 32, 31, { Size = UDim2.fromOffset(480, 42), Position = UDim2.fromOffset(1100, 668) })
		end
	end
	ukladTelefonu()
	gui:GetPropertyChangedSignal("Enabled"):Connect(function()
		if gui.Enabled then
			ukladTelefonu()
		end
	end)
	local infoNr = 0
	local function pokazInfo(tekst: string, kolor: Color3?)
		infoNr += 1
		local nr = infoNr
		info.Text = tekst
		info.TextColor3 = kolor or Color3.fromRGB(255, 226, 120)
		info.Visible = true
		task.delay(2.6, function()
			if infoNr == nr then
				info.Visible = false
			end
		end)
	end

	local function policz(): (number, number)
		local n, razem = 0, 0
		for uid in pairs(zaznaczone) do
			if Stan.definicja(uid) then
				n += 1
				razem += cena(uid)
			else
				zaznaczone[uid] = nil -- przedmiot zniknął (np. łączenie biżuterii)
			end
		end
		return n, razem
	end

	local function odswiezPrzyciski()
		local n, razem = policz()
		anulujBtn.Visible = aktywny
		suma.Visible = aktywny
		if aktywny and czekaNaPotwierdzenie and n > 0 then
			Male.ustawKolor(sellBtn, "Pomaranczowa")
			sellLbl.Text = "CONFIRM"
			sumaLbl.Text = "+" .. Liczby.skrot(razem)
		elseif aktywny then
			Male.ustawKolor(sellBtn, if n > 0 then "Zielona" else "Szara")
			sellLbl.Text = if n > 0 then "SELL " .. n else "SELECT"
			sumaLbl.Text = "+" .. Liczby.skrot(razem)
		else
			Male.ustawKolor(sellBtn, "Czerwona")
			sellLbl.Text = "MULTI SELL"
		end
	end

	-- czerwony X na zaznaczonym przedmiocie (nakładka w slocie, nad ikoną i ramką)
	local function rysujSlot(slot: GuiObject, id: string?)
		local x = slot:FindFirstChild("SprzedazX")
		local zazn = aktywny and id ~= nil and zaznaczone[id] == true
		if zazn and not x then
			local ikona = slot:FindFirstChild("Icon") :: GuiObject?
			local z = (if ikona then ikona.ZIndex else slot.ZIndex) + 4
			x = new("Frame", { Name = "SprzedazX", BackgroundColor3 = Color3.fromRGB(150, 20, 30), BackgroundTransparency = 0.72,
				Size = UDim2.fromScale(1, 1), ZIndex = z }, slot)
			new("UICorner", { CornerRadius = UDim.new(0.16, 0) }, x)
			new("ImageLabel", { BackgroundTransparency = 1, Image = IKONA_X, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
				Position = UDim2.fromScale(0.74, 0.26), Size = UDim2.fromScale(0.46, 0.46), ZIndex = z + 1 }, x)
			local sc = new("UIScale", { Scale = 0.4 }, x)
			TS:Create(sc, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		elseif not zazn and x then
			x:Destroy()
		end
	end

	local function rysujWszystkie()
		for _, s in ipairs(o.sloty) do
			rysujSlot(s, o.get(s))
		end
	end

	local function ustawTryb(t: boolean)
		aktywny = t
		czekaNaPotwierdzenie = false
		if not t then
			table.clear(zaznaczone)
		end
		rysujWszystkie()
		odswiezPrzyciski()
	end

	local function potrzas(obj: GuiObject)
		task.spawn(function()
			for _, r in ipairs({ 12, -10, 7, -4, 0 }) do
				obj.Rotation = r
				task.wait(0.05)
			end
		end)
	end

	-- Rybki lecą łukiem z miejsc sprzedanych przedmiotów do licznika Rybek; liczba rośnie, gdy dolatują
	local function lotRybek(zrodla: { Vector2 }, staraLiczba: number, nowaLiczba: number)
		if not licznik then
			return
		end
		local liczba = licznik:FindFirstChild("Liczba") :: TextLabel?
		local ikonaCel = licznik:FindFirstChild("Rybka") :: GuiObject?
		local cel = (ikonaCel or licznik).AbsolutePosition + (ikonaCel or licznik).AbsoluteSize / 2
		licznik:SetAttribute("Recznie", true)
		local warstwa = new("Frame", { Name = "LotRybek", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 60 }, gui)
		local ile = math.clamp(#zrodla * 3, 6, 24)
		local doleciale = 0
		local function ustawLiczbe(k: number)
			if liczba then
				liczba.Text = Liczby.skrot(math.floor(staraLiczba + (nowaLiczba - staraLiczba) * k + 0.5))
			end
		end
		ustawLiczbe(0)
		local inset = game:GetService("GuiService"):GetGuiInset()
		for i = 1, ile do
			local a = zrodla[(i - 1) % #zrodla + 1] + Vector2.new(math.random(-18, 18), math.random(-14, 14))
			local bok = math.random(34, 46)
			local ryba = new("ImageLabel", { BackgroundTransparency = 1, Image = RYBKA, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
				Position = UDim2.fromOffset(a.X + inset.X, a.Y + inset.Y), Size = UDim2.fromOffset(bok, bok), Rotation = math.random(-25, 25),
				ZIndex = 61 }, warstwa)
			local luk = 110 + math.random() * 120
			local t0 = os.clock() + (i - 1) * 0.06
			local czas = 0.55 + math.random() * 0.15
			local conn
			conn = RunService.RenderStepped:Connect(function()
				local u = math.clamp((os.clock() - t0) / czas, 0, 1)
				if os.clock() < t0 then
					return
				end
				local e = u * u * (3 - 2 * u)
				local srodek = (a + cel) / 2 - Vector2.new(0, luk)
				local p = a:Lerp(srodek, e):Lerp(srodek:Lerp(cel, e), e)
				ryba.Position = UDim2.fromOffset(p.X + inset.X, p.Y + inset.Y)
				ryba.Rotation += 8
				local k = 1 - 0.5 * e
				ryba.Size = UDim2.fromOffset(bok * k, bok * k)
				if u >= 1 then
					conn:Disconnect()
					ryba:Destroy()
					doleciale += 1
					ustawLiczbe(doleciale / ile)
					local sc = licznik:FindFirstChildOfClass("UIScale") or new("UIScale", {}, licznik)
					sc.Scale = 1.12
					TS:Create(sc, TweenInfo.new(0.12), { Scale = 1 }):Play()
					if doleciale >= ile then
						warstwa:Destroy()
						licznik:SetAttribute("Recznie", nil)
					end
				end
			end)
		end
		-- zabezpieczenie: licznik wraca do atrybutu Gold, nawet gdy okno zniknie w trakcie lotu
		task.delay(3, function()
			if warstwa.Parent then
				warstwa:Destroy()
			end
			licznik:SetAttribute("Recznie", nil)
		end)
	end

	local function sprzedaj()
		if trwa then
			return
		end
		local n = policz()
		if n == 0 then
			pokazInfo("Tap items in your backpack to mark them")
			potrzas(sellBtn)
			return
		end
		-- Epic i wyżej: najpierw CONFIRM (D-277), dopiero kolejne naciśnięcie sprzedaje
		if not czekaNaPotwierdzenie then
			local ileWysokich = 0
			for uid in pairs(zaznaczone) do
				if wysoka(uid) then
					ileWysokich += 1
				end
			end
			if ileWysokich > 0 then
				czekaNaPotwierdzenie = true
				odswiezPrzyciski()
				pokazInfo(ileWysokich .. " valuable " .. (if ileWysokich == 1 then "item" else "items") .. "! Tap CONFIRM to sell",
					Color3.fromRGB(255, 170, 90))
				potrzas(sellBtn)
				return
			end
		end
		trwa = true
		-- miejsca na ekranie zaznaczonych przedmiotów (start lotu Rybek), zanim znikną z plecaka
		local miejsca: { [string]: Vector2 } = {}
		for _, s in ipairs(o.sloty) do
			local id = o.get(s)
			if id and zaznaczone[id] and s.AbsoluteSize.X > 0 then
				miejsca[id] = s.AbsolutePosition + s.AbsoluteSize / 2
			end
		end
		local grupy: { [string]: { string } } = { Kuznia = {}, Bizuteria = {}, Kowal = {} }
		-- składniki idą do kuźni jako „skladnik:<id>” (D-292); odpowiedź mapujemy z powrotem na id plecaka
		local zSkladnika: { [string]: string } = {}
		for uid in pairs(zaznaczone) do
			local w = wlasciciel(uid)
			if w == "Skladnik" then
				local d = Stan.definicja(uid)
				local klucz = "skladnik:" .. tostring(d and d.skladnikId)
				zSkladnika[klucz] = uid
				if #grupy.Kuznia < MAKS_NA_RAZ then
					table.insert(grupy.Kuznia, klucz)
				end
			elseif w and #grupy[w] < MAKS_NA_RAZ then
				table.insert(grupy[w], uid)
			end
		end
		local stare = gracz:GetAttribute("Gold")
		stare = if type(stare) == "number" then stare else 0
		local zarobek = 0
		local sprzedane: { string } = {}
		local odmowy: { [string]: number } = {}
		local blad: string? = nil
		-- przedmioty kowala: po jednym (sklep kowala sprzedaje jedno id na wywołanie), wynik w tym samym kształcie
		for _, id in ipairs(grupy.Kowal) do
			local r = wolaj("Kowal", "sprzedaj", id)
			if r.ok == true then
				zarobek += if type(r.zloto) == "number" then r.zloto else 0
				table.insert(sprzedane, id)
				Stan.usunKowala(id)
			else
				local k = TEKSTY_ODMOWY[tostring(r.powod)] or "try again" -- nigdy sam kod odmowy (Paweł 23.12.2026)
				odmowy[k] = (odmowy[k] or 0) + 1
			end
		end
		for _, nazwa in ipairs({ "Kuznia", "Bizuteria" }) do
			local uidy = grupy[nazwa]
			if #uidy > 0 then
				local w = wolaj(nazwa, "sprzedaj", uidy, true)
				if type(w.zloto) == "number" then
					zarobek += w.zloto
				end
				for _, uid in ipairs(if type(w.sprzedane) == "table" then w.sprzedane else {}) do
					if type(uid) == "string" then
						local plecak = zSkladnika[uid]
						table.insert(sprzedane, plecak or uid)
						if plecak then
							Stan.usunSkladnik(plecak) -- cały stos składnika (D-292)
						elseif nazwa == "Kuznia" then
							Stan.usunWykuty(uid)
						else
							Stan.usunBizuterie(uid)
						end
					end
				end
				for _, powod in pairs(if type(w.odmowy) == "table" then w.odmowy else {}) do
					local k = TEKSTY_ODMOWY[tostring(powod)] or "try again"
					odmowy[k] = (odmowy[k] or 0) + 1
				end
				if not w.ok and #uidy > 0 and next(w.odmowy or {}) == nil then
					blad = w.tekst or "Could not sell. Try again."
				end
			end
		end
		Stan.zmieniono()
		trwa = false
		if #sprzedane > 0 then
			local zrodla = {}
			for _, uid in ipairs(sprzedane) do
				if miejsca[uid] then
					table.insert(zrodla, miejsca[uid])
				end
			end
			if #zrodla == 0 then
				table.insert(zrodla, sellBtn.AbsolutePosition + sellBtn.AbsoluteSize / 2)
			end
			lotRybek(zrodla, stare, stare + zarobek)
			pokazInfo("Sold " .. #sprzedane .. (if #sprzedane == 1 then " item" else " items") .. " for " .. Liczby.skrot(zarobek) .. " fish",
				Color3.fromRGB(150, 240, 120))
		end
		local kept = {}
		for k, ile in pairs(odmowy) do
			table.insert(kept, ile .. " " .. k)
		end
		if #kept > 0 then
			task.delay(if #sprzedane > 0 then 1.4 else 0, function()
				pokazInfo("Kept: " .. table.concat(kept, ", "))
			end)
		elseif blad and #sprzedane == 0 then
			pokazInfo(blad, Color3.fromRGB(255, 140, 120))
		end
		ustawTryb(false)
	end

	sellBtn.Activated:Connect(function()
		if aktywny then
			sprzedaj()
		else
			ustawTryb(true)
			pokazInfo("Tap items to mark them for selling")
		end
	end)
	anulujBtn.Activated:Connect(function()
		ustawTryb(false)
	end)
	-- zamknięcie okna kończy tryb bez sprzedaży
	gui:GetPropertyChangedSignal("Enabled"):Connect(function()
		if not gui.Enabled and aktywny and not trwa then
			ustawTryb(false)
		end
	end)
	-- przyciski tylko przy plecaku z przedmiotami (na zakładce SKILLS strzałek stron nie ma)
	local pages: GuiObject? = o.pages
	if pages then
		local function widok()
			sellBtn.Visible = pages.Visible
			if not pages.Visible and aktywny then
				ustawTryb(false)
			end
		end
		pages:GetPropertyChangedSignal("Visible"):Connect(widok)
		widok()
	end
	odswiezPrzyciski()

	local S = {}
	function S.aktywny(): boolean
		return aktywny
	end
	-- klik w slot w trybie zaznaczania: true = obsłużony (okno nie zaczyna przeciągania ani dwukliku)
	function S.klik(slot: GuiObject): boolean
		if not aktywny then
			return false
		end
		local id = o.get(slot)
		if not id then
			return true
		end
		if not o.isBag(slot) then
			potrzas(slot)
			pokazInfo("Unequip it first to sell it")
			return true
		end
		if not wlasciciel(id) then
			potrzas(slot)
			pokazInfo("This item can't be sold")
			return true
		end
		if zaznaczone[id] then
			zaznaczone[id] = nil
		else
			zaznaczone[id] = true
		end
		czekaNaPotwierdzenie = false -- inne zaznaczenie = potwierdzenie od nowa
		rysujSlot(slot, id)
		odswiezPrzyciski()
		sumaSkala.Scale = 1.15
		TS:Create(sumaSkala, TweenInfo.new(0.14), { Scale = 1 }):Play()
		return true
	end
	-- SELL z menu kołowego przedmiotu: jedna sztuka; Epic i wyżej przechodzi w tryb zaznaczania z CONFIRM
	function S.cena(id: string?): number?
		if not id or not wlasciciel(id) then
			return nil
		end
		return cena(id)
	end
	function S.sprzedajJeden(slot: GuiObject): string?
		local id = o.get(slot)
		if not id or trwa then
			return nil
		end
		if not o.isBag(slot) then
			return "UNEQUIP IT FIRST"
		end
		if not wlasciciel(id) then
			return "THIS ITEM CAN'T BE SOLD"
		end
		table.clear(zaznaczone)
		zaznaczone[id] = true
		aktywny = true
		if wysoka(id) then
			czekaNaPotwierdzenie = true
			rysujWszystkie()
			odswiezPrzyciski()
			pokazInfo("Valuable item! Tap CONFIRM to sell", Color3.fromRGB(255, 170, 90))
			potrzas(sellBtn)
		else
			czekaNaPotwierdzenie = false
			rysujWszystkie()
			task.spawn(sprzedaj)
		end
		return nil
	end
	S.rysujSlot = rysujSlot
	S.odswiez = function()
		rysujWszystkie()
		odswiezPrzyciski()
	end
	return S
end

return M
