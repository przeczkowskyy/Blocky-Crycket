--[[
	OknoUlepszania — strona UPGRADE w oknie kuźni: ulepszanie OCEN statystyk wykutych egzemplarzy na kole (D-245,
	Paweł 7.12.2026). Wygląd Candy Sky według makiety 22 (9.12.2026), koło według makiety 23 i 23b (moduł KoloOcen).

	Układ: lewy panel YOUR ITEMS — egzemplarze gracza w ramkach rzadkości (wybrany w złotej obwódce); prawy panel —
	przedmiot na podeście, nazwa, „1. Pick a stat” (wiersze: plakietka oceny, ikona, skrót, wartość; wybrany na złotym
	wierszu z „teraz > po”), „2. Pick your goal” (oś ocen F–SSS z łączną szansą pod każdą oceną, NOW i GOAL nad osią),
	karta podsumowania (statystyka, ocena teraz → cel, liczba rolek i szansa), zielony UPGRADE z ceną w Rybkach i pasek
	z zasadą: każda rolka startuje od oceny startowej i kosztuje Rybki, pudło kończy próbę, przedmiot nigdy nie przepada.

	Wynik losuje SERWER kuźni (swiat/kuznia: „ulepszenie” → plany, „ulepsz” → przebieg rolek); okno tylko go odgrywa
	na kole (KoloOcen.pokaz) w warstwie scenki.

	M.zbuduj(ctx) → { odswiez = fn }
	ctx = { strona, Q = fn(x, y) → UDim2 (punkt makiety na stronie), scena, L, Dane, dostawca = fn, ekwipunek, podpowiedz,
	        say = fn, zajete = fn(bool?) }
]]
local TS = game:GetService("TweenService")
local RS = game:GetService("ReplicatedStorage")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local KoloOcen = require(script.Parent:WaitForChild("KoloOcen")) :: any

local M = {}

local SKROT = { bron = "DMG", pancerz = "ARM", tarcza = "BLOCK", Strength = "STR", Constitution = "CON", Intelligence = "INT",
	Dexterity = "DEX", Luck = "LUCK" }
local SRODEK = Vector2.new(0.5, 0.5)
local ZIELONY = Color3.fromRGB(98, 208, 110)
local NIEB = Rama.NIEB_TXT
local GRANAT = Rama.GRANAT

local function rozm(w: number, h: number): UDim2
	return UDim2.fromOffset(w, h)
end

-- D-272: egzemplarz z kuźni daje w walce statystyki × mnożnik sprzętu — okno pokazuje te same liczby co karta
-- przedmiotu i walka (PodpowiedzPrzedmiotu.wWalce; Paweł, playtest #19)
local okPodp, Podpowiedz = pcall(function()
	return require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu", 10)) :: any
end)

-- wartość statystyki do pokazania: blok w procentach, reszta skrótem liczby (D-252)
local function wartosc(stat: string, v: any): string
	if type(v) ~= "number" then
		return tostring(v or "")
	end
	if stat == "tarcza" then
		return tostring(math.floor(v * 100 + 0.5)) .. "%"
	end
	if okPodp and Podpowiedz and Podpowiedz.wWalce then
		v = Podpowiedz.wWalce(stat, v)
	end
	return Liczby.skrot(math.floor(v + 0.5))
end

local function procent(s: number): string
	local p = s * 100
	return string.format(if p >= 10 then "%.0f%%" elseif p >= 1 then "%.1f%%" else "%.2f%%", p)
end

function M.zbuduj(ctx: any): any
	local L, Dane, Q = ctx.L, ctx.Dane, ctx.Q
	local new = L.new
	local strona: GuiObject = ctx.strona
	local KZ = Kit.Kuznia

	local function panelKuzni(x0: number, y0: number, x1: number, y1: number): GuiObject
		return Rama.plytka(strona, KZ.Panel, { Position = Q(x0, y0), Size = rozm(x1 - x0, y1 - y0), ZIndex = 3 }, 40, 0.7)
	end
	panelKuzni(196, 236, 696, 932)
	panelKuzni(716, 236, 1722, 932)

	------------------------------------------------------------ lewy panel: przedmioty gracza
	Rama.napis(strona, "YOUR ITEMS", { AnchorPoint = SRODEK, Position = Q(446, 272), Size = rozm(400, 46), ZIndex = 4 }, 40, 3.5)
	local lista = new("ScrollingFrame", { Name = "Lista", Position = Q(212, 310), Size = rozm(470, 606), BackgroundTransparency = 1, BorderSizePixel = 0,
		CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6, ScrollBarImageColor3 = NIEB, ZIndex = 4 }, strona)
	new("UIGridLayout", { CellSize = rozm(102, 102), CellPadding = rozm(14, 14), SortOrder = Enum.SortOrder.LayoutOrder }, lista)
	new("UIPadding", { PaddingLeft = UDim.new(0, 7), PaddingTop = UDim.new(0, 9), PaddingBottom = UDim.new(0, 9) }, lista)
	local pusto = Rama.tresc(strona, "Forge items first", { AnchorPoint = SRODEK, Position = Q(446, 560), Size = rozm(400, 34), TextColor3 = NIEB,
		Visible = false, ZIndex = 4 }, 28)

	------------------------------------------------------------ prawy panel: podest, nazwa, statystyki
	local poswiata = new("ImageLabel", { BackgroundTransparency = 1, Image = L.Icons.KuzniaPoswiata or "", ImageColor3 = Color3.fromRGB(150, 205, 255),
		ImageTransparency = 0.4, AnchorPoint = SRODEK, Position = Q(896, 350), Size = rozm(300, 300), ZIndex = 4 }, strona)
	TS:Create(poswiata, TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { ImageTransparency = 0.15 }):Play()
	-- podest mniejszy niż na makiecie, żeby nie wchodził na napis „2. Pick your goal” (glitch z podglądu 9.12)
	new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Podest[1], ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK, Position = Q(896, 436),
		Size = rozm(264, 138), ZIndex = 4 }, strona)
	local slot = new("Frame", { Name = "Slot", BackgroundTransparency = 1, AnchorPoint = SRODEK, Position = Q(896, 340), Size = rozm(150, 150), ZIndex = 5 }, strona)
	local slotHint = Rama.tresc(strona, "Pick an item", { AnchorPoint = SRODEK, Position = Q(896, 340), Size = rozm(260, 34), TextColor3 = NIEB, ZIndex = 6 }, 28)
	local nazwaLbl = Rama.napis(strona, "", { AnchorPoint = Vector2.new(0, 0.5), Position = Q(1090, 264), Size = rozm(440, 50),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, 46, 4)
	local krok1 = Rama.tresc(strona, "1. Pick a stat", { AnchorPoint = Vector2.new(1, 0.5), Position = Q(1706, 266), Size = rozm(180, 30),
		TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = NIEB, ZIndex = 4 }, 24)
	local statyBox = new("Frame", { Name = "Staty", BackgroundTransparency = 1, Position = Q(1090, 298), Size = rozm(616, 196), ZIndex = 4 }, strona)

	------------------------------------------------------------ cel: oś ocen F–SSS
	local krok2 = Rama.tresc(strona, "2. Pick your goal", { AnchorPoint = Vector2.new(0, 0.5), Position = Q(760, 528), Size = rozm(300, 30),
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = NIEB, ZIndex = 4 }, 24)
	local skad = Rama.tresc(strona, "", { AnchorPoint = Vector2.new(1, 0.5), Position = Q(1696, 528), Size = rozm(400, 28),
		TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = NIEB, ZIndex = 4 }, 22)
	local OCENY = KoloOcen.KOLEJNOSC
	local function xOceny(i: number): number
		-- oś węższa niż na makiecie: szeroka plakietka SSS nie dotyka prawej ramki panelu (Paweł 9.12)
		return 800 + (i - 1) * (836 / math.max(1, #OCENY - 1))
	end
	-- oś z grafik: pusty pasek, na nim złoty odsłaniany ramką przycinającą do wybranego celu
	local DL_OSI = xOceny(#OCENY) - xOceny(1)
	KoloOcen.pasek(strona, false, { AnchorPoint = Vector2.new(0, 0.5), Position = Q(xOceny(1), 621), Size = rozm(DL_OSI, 26), ZIndex = 4 })
	local osZlota = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, AnchorPoint = Vector2.new(0, 0.5), Position = Q(xOceny(1), 621),
		Size = rozm(0, 26), ZIndex = 4 }, strona)
	KoloOcen.pasek(osZlota, true, { Size = rozm(DL_OSI, 26), ZIndex = 4 })
	-- złoty pierścień z arkusza za wybranym celem, lekko pulsuje
	local ZP = KZ.ZlotyPierscien
	local wyroznienie = new("ImageLabel", { BackgroundTransparency = 1, Image = ZP[1], ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = Q(xOceny(1), 621), Size = rozm(104, 104), Visible = false, ZIndex = 5 }, strona)
	TS:Create(new("UIScale", {}, wyroznienie), TweenInfo.new(0.8, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.08 }):Play()
	local stopnie: { any } = {}
	for i, o in ipairs(OCENY) do
		local b = new("TextButton", { Name = "Ocena" .. o, Text = "", AutoButtonColor = false, BackgroundTransparency = 1, AnchorPoint = SRODEK,
			Position = Q(xOceny(i), 621), Size = rozm(80, 80), ZIndex = 6 }, strona)
		local p = KoloOcen.plakietka(b, o, { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.82, 0.82), ZIndex = 6 })
		local pod = Rama.napis(strona, "", { AnchorPoint = SRODEK, Position = Q(xOceny(i), 686), Size = rozm(110, 28), ZIndex = 4 }, 24, 2.5)
		Rama.sprezyna(b)
		stopnie[i] = { b = b, p = p, pod = pod, o = o }
	end
	local function znacznik(tekst: string, kolor: Color3): GuiObject
		local z = L.pigulkaKolor(strona, tekst, kolor, { AnchorPoint = SRODEK, Position = Q(xOceny(1), 562), Size = rozm(74, 30), Visible = false, ZIndex = 6 }, 18)
		return z
	end
	local tagNow = znacznik("NOW", Color3.fromHex("2C84E2"))
	local tagGoal = znacznik("GOAL", Color3.fromHex("E89616"))

	------------------------------------------------------------ podsumowanie, UPGRADE, zasada
	-- karta wyższa niż na makiecie (108 zamiast 92): opis nie wchodzi na dolną krawędź ramki (glitch z podglądu 9.12)
	local karta = L.bialaKarta(strona, { Position = Q(760, 730), Size = rozm(468, 108), ZIndex = 4 })
	local RY = 36 -- wiersz statystyki w karcie
	local sumIkona = new("ImageLabel", { BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK, Position = UDim2.fromOffset(48, RY),
		Size = rozm(42, 42), ZIndex = 5 }, karta)
	local sumNazwa = Rama.napis(karta, "", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(76, RY), Size = rozm(92, 32),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 30, 3)
	local sumTeraz = KoloOcen.plakietka(karta, "F", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(186, RY), Size = rozm(38, 38), ZIndex = 5 })
	local sumWart = Rama.napis(karta, "", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(214, RY), Size = rozm(92, 30),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 28, 3)
	local sumCel = KoloOcen.plakietka(karta, "F", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(332, RY), Size = rozm(38, 38), ZIndex = 5 })
	local sumPotem = Rama.napis(karta, "", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(360, RY), Size = rozm(90, 32),
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = ZIELONY, ZIndex = 5 }, 30, 3)
	local sumOpis = Rama.tresc(karta, "", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(234, 76), Size = rozm(420, 24), ZIndex = 5 }, 21)
	local sumElem = { sumIkona, sumNazwa, sumTeraz, sumWart, sumCel, sumPotem }

	local upBtn = L.zielonyGuzik(strona, "", { Name = "Upgrade", AnchorPoint = SRODEK, Position = Q(1474, 778), Size = rozm(436, 96), ZIndex = 4 }, 50)
	local upLbl = Rama.napis(upBtn, "UPGRADE", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(46, 46), Size = rozm(230, 54),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 6 }, 50, 4)
	local cenaLbl = Rama.napis(upBtn, "", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(366, 48), Size = rozm(100, 44),
		TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 6 }, 40, 3)
	new("ImageLabel", { BackgroundTransparency = 1, Image = Kit.Menu.Rybka, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromOffset(396, 48), Size = rozm(50, 50), ZIndex = 6 }, upBtn)

	-- miętowa pigułka podpowiedzi z arkusza (KuzInfo)
	local zasada = Rama.plytka(strona, KZ.Info, { Position = Q(760, 868), Size = rozm(936, 48), ZIndex = 4 }, nil, 48 / KZ.Info[3])
	local zasadaLbl = Rama.tresc(zasada, "", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -48, 0, 26),
		TextColor3 = Color3.fromRGB(40, 120, 50), ZIndex = 5 }, 22)

	------------------------------------------------------------ stan strony
	local przedmioty: { any } = {}
	local wybrany: any = nil
	local plan: any = nil -- odpowiedź serwera „ulepszenie” dla wybranego przedmiotu
	local stat: string? = nil
	local cel: string? = nil

	local function planStatystyki(id: string?): any
		for _, s in ipairs(plan and plan.statystyki or {}) do
			if s.id == id then
				return s
			end
		end
		return nil
	end
	local function celPlanu(s: any, o: string?): any
		for _, c in ipairs(s and s.cele or {}) do
			if c.ocena == o then
				return c
			end
		end
		return nil
	end
	local function indeks(o: string?): number
		return table.find(OCENY, o or "") or 1
	end
	local function wyglad(id: string): any
		return ctx.podpowiedz and ctx.podpowiedz.wygladStatystyki(id)
	end
	local function ustawIkone(img: ImageLabel, id: string)
		local wy = wyglad(id)
		img.Image = wy and wy.obraz or ""
		img.ImageRectOffset = wy and wy.wycinek or Vector2.zero
		img.ImageRectSize = wy and wy.rozmiar or Vector2.zero
	end

	local rysujWybrany: () -> ()

	local function rysujStaty()
		for _, c in ipairs(statyBox:GetChildren()) do
			if c:IsA("GuiObject") then
				c:Destroy()
			end
		end
		local lst = plan and plan.statystyki or {}
		local n = #lst
		local krok = math.min(64, 196 / math.max(1, n))
		local h = krok - 8
		for i, s in ipairs(lst) do
			local wyb = s.id == stat
			local czesc = if wyb then KZ.WierszZloty else KZ.Wiersz
			local row = Rama.plytka(statyBox, czesc, { Name = s.id, Position = UDim2.fromOffset(0, (i - 1) * krok), Size = rozm(616, h), ZIndex = 4 },
				nil, h / czesc[3], "ImageButton")
			KoloOcen.plakietka(row, s.ocena, { AnchorPoint = SRODEK, Position = UDim2.fromOffset(36, h / 2), Size = rozm(h * 0.78, h * 0.78), ZIndex = 5 }, 2.5)
			local ik = new("ImageLabel", { BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK, Position = UDim2.fromOffset(92, h / 2),
				Size = rozm(h * 0.68, h * 0.68), ZIndex = 5 }, row)
			ustawIkone(ik, s.id)
			Rama.napis(row, SKROT[s.id] or string.upper(s.id), { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(124, h / 2), Size = rozm(200, h * 0.62),
				TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 34, 3)
			local c = if wyb then celPlanu(s, cel) else nil
			local tekst = wartosc(s.id, s.wartosc)
			if c then
				tekst ..= " > " .. wartosc(s.id, c.potem)
			elseif #(s.cele or {}) == 0 then
				tekst ..= "  MAX"
			end
			Rama.napis(row, tekst, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(604, h / 2), Size = rozm(260, h * 0.64),
				TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = if c then ZIELONY else Color3.new(1, 1, 1), ZIndex = 5 }, 36, 3)
			Rama.sprezyna(row)
			row.Activated:Connect(function()
				if ctx.zajete() then
					return
				end
				if #(s.cele or {}) == 0 then
					return ctx.say("This stat is at the top grade")
				end
				stat = s.id
				local pierwszy = s.cele[1]
				cel = pierwszy and pierwszy.ocena or nil
				L.sound("tick", 0.3, 1.1)
				rysujWybrany()
			end)
		end
	end

	local function rysujOs()
		local s = planStatystyki(stat)
		local iOb = indeks(s and s.ocena)
		local iCel = if cel then indeks(cel) else nil
		local iStart = if plan and plan.start and plan.start ~= "obecna" then indeks(plan.start) else iOb
		for i, st in ipairs(stopnie) do
			local c = celPlanu(s, st.o)
			local swiec = s ~= nil and (i <= (iCel or iOb))
			KoloOcen.przygas(st.p, not swiec)
			local zObrysem = true
			if s and i == iStart and iStart < iOb then
				st.pod.Text, st.pod.TextColor3, st.pod.FontFace = "start", NIEB, Rama.FREDOKA
				zObrysem = false
			elseif c then
				st.pod.Text, st.pod.TextColor3, st.pod.FontFace = procent(c.szansa), Color3.new(1, 1, 1), Rama.LG
			else
				st.pod.Text = ""
			end
			local obrys = st.pod:FindFirstChildOfClass("UIStroke")
			if obrys then
				obrys.Enabled = zObrysem
			end
		end
		osZlota.Size = rozm(if s then xOceny(iCel or iOb) - xOceny(1) + 10 else 0, 26)
		tagNow.Visible = s ~= nil
		tagNow.Position = Q(xOceny(iOb), 562)
		tagGoal.Visible = iCel ~= nil
		wyroznienie.Visible = iCel ~= nil
		if iCel then
			tagGoal.Position = Q(xOceny(iCel), 562)
			wyroznienie.Position = Q(xOceny(iCel), 621)
		end
		skad.Text = if s and plan then (if plan.start == "obecna" then "total chance from your grade" else "total chance from " .. tostring(plan.start or "F")) else ""
	end

	local function rysujPodsumowanie()
		local s = planStatystyki(stat)
		local c = celPlanu(s, cel)
		for _, e in ipairs(sumElem) do
			e.Visible = c ~= nil
		end
		krok1.Visible = plan ~= nil
		krok2.Visible = plan ~= nil
		local koszt = plan and plan.kosztRolki or 0
		if c and s then
			ustawIkone(sumIkona, s.id)
			sumNazwa.Text = SKROT[s.id] or string.upper(s.id)
			KoloOcen.ustaw(sumTeraz, s.ocena)
			sumWart.Text = wartosc(s.id, s.wartosc) .. "  >"
			KoloOcen.ustaw(sumCel, c.ocena)
			sumPotem.Text = wartosc(s.id, c.potem)
			sumOpis.Text = string.format("%d roll%s in a row  -  %s to reach %s", c.rolek, if c.rolek == 1 then "" else "s", procent(c.szansa), c.ocena)
			sumOpis.TextColor3 = GRANAT
			cenaLbl.Text = Liczby.skrot(c.kosztMaks)
			-- za mało Rybek na wszystkie rolki — cena czerwona, jak na FORGE i ENCHANT (playtest #31, Paweł 14.12.2026)
			local ma = tonumber(game:GetService("Players").LocalPlayer:GetAttribute("Gold")) or 0
			cenaLbl.TextColor3 = if ma < c.kosztMaks then Color3.fromRGB(255, 90, 90) else Color3.new(1, 1, 1)
		else
			sumOpis.Text = if wybrany then (if plan then "Pick a stat and a goal" else "The forge server is needed") else "Pick an item on the left"
			sumOpis.TextColor3 = NIEB
			cenaLbl.Text = ""
		end
		local gotowe = c ~= nil
		upBtn.ImageColor3 = if gotowe then Color3.new(1, 1, 1) else Color3.fromRGB(175, 185, 195)
		upLbl.TextColor3 = if gotowe then Color3.new(1, 1, 1) else Color3.fromRGB(225, 228, 232)
		local start = if plan and plan.start and plan.start ~= "obecna" then tostring(plan.start) else "your grade"
		zasadaLbl.Text = if plan and koszt > 0
			then string.format("Each roll starts at %s and costs %s fish  -  a miss ends the try  -  your item is never lost", start,
				Liczby.skrot(koszt))
			else "Each roll costs fish  -  a miss ends the try  -  your item is never lost"
	end

	rysujWybrany = function()
		for _, c in ipairs(slot:GetChildren()) do
			if c:IsA("GuiObject") then
				c:Destroy()
			end
		end
		slotHint.Visible = wybrany == nil
		nazwaLbl.Text = if wybrany then string.upper(wybrany.nazwa or "?") else ""
		local rz = wybrany and Dane.RzadkoscPoId[wybrany.rzadkosc]
		nazwaLbl.TextColor3 = if rz then rz.kolor:Lerp(Color3.new(1, 1, 1), 0.15) else Color3.new(1, 1, 1)
		if wybrany then
			local f = L.ramkaPrzedmiotu(slot, wybrany.rzadkosc, Color3.new(), wybrany.ikona, { Size = UDim2.fromScale(1, 1), ZIndex = 6 })
			local sc = new("UIScale", { Scale = 0.6 }, f)
			TS:Create(sc, L.POP, { Scale = 1 }):Play()
		end
		rysujStaty()
		rysujOs()
		rysujPodsumowanie()
	end

	local function wczytajPlan()
		plan = nil
		local D = ctx.dostawca()
		if not wybrany or not D.ulepszenie then
			return
		end
		local w = D.ulepszenie(wybrany.uid)
		if not w.ok then
			ctx.say(w.tekst or "Cannot load upgrade")
			return
		end
		plan = w
		if w.przedmiot then
			wybrany = w.przedmiot
		end
		-- statystyka i cel zostają, jeśli dalej są możliwe; inaczej pierwsza statystyka z celem i najbliższy cel
		local s = planStatystyki(stat)
		if not s or #(s.cele or {}) == 0 then
			stat, s = nil, nil
			for _, x in ipairs(w.statystyki or {}) do
				if #(x.cele or {}) > 0 then
					stat, s = x.id, x
					break
				end
			end
		end
		if not celPlanu(s, cel) then
			cel = s and s.cele[1] and s.cele[1].ocena or nil
		end
	end

	local function rysujListe()
		for _, c in ipairs(lista:GetChildren()) do
			if c:IsA("GuiObject") then
				c:Destroy()
			end
		end
		pusto.Visible = #przedmioty == 0
		for i, p in ipairs(przedmioty) do
			local b = new("TextButton", { Text = "", AutoButtonColor = false, BackgroundTransparency = 1, LayoutOrder = i, ZIndex = 5 }, lista)
			L.ramkaPrzedmiotu(b, p.rzadkosc, Color3.new(), p.ikona, { Size = UDim2.fromScale(1, 1), ZIndex = 5 })
			if wybrany and p.uid == wybrany.uid then
				-- złota ramka wyboru z arkusza (KuzZaznaczenie), trochę większa od kafla
				new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Zaznaczenie[1], ScaleType = Enum.ScaleType.Stretch, AnchorPoint = SRODEK,
					Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 12, 1, 12), ZIndex = 8 }, b)
			end
			Rama.sprezyna(b)
			b.Activated:Connect(function()
				if ctx.zajete() then
					return
				end
				wybrany = p
				L.sound("tick", 0.3, 1.2)
				wczytajPlan()
				rysujListe()
				rysujWybrany()
			end)
		end
	end

	local function odswiez()
		local D = ctx.dostawca()
		local st = D.stan()
		przedmioty = st.przedmioty or {}
		-- wybrany mógł się zmienić (ulepszony) — szukamy go po uid
		if wybrany then
			local nowy = nil
			for _, p in ipairs(przedmioty) do
				if p.uid == wybrany.uid then
					nowy = p
				end
			end
			wybrany = nowy
		end
		wczytajPlan()
		rysujListe()
		rysujWybrany()
	end

	for _, st in ipairs(stopnie) do
		st.b.Activated:Connect(function()
			if ctx.zajete() then
				return
			end
			local s = planStatystyki(stat)
			if not s then
				return
			end
			if not celPlanu(s, st.o) then
				return ctx.say(if indeks(st.o) <= indeks(s.ocena) then "Pick a grade above the current one" else "Not available")
			end
			cel = st.o
			L.sound("tick", 0.3, 0.9 + indeks(st.o) * 0.06)
			rysujWybrany()
		end)
	end

	------------------------------------------------------------ UPGRADE → serwer losuje, koło odgrywa
	upBtn.Activated:Connect(function()
		if ctx.zajete() or not wybrany then
			return
		end
		local s = planStatystyki(stat)
		local c = celPlanu(s, cel)
		if not s or not c then
			return
		end
		local D = ctx.dostawca()
		if not D.ulepsz then
			return ctx.say("Upgrading needs the forge server")
		end
		ctx.zajete(true)
		local w = D.ulepsz(wybrany.uid, s.id, c.ocena)
		if not w.ok then
			ctx.zajete(false)
			return ctx.say(w.tekst or "Cannot upgrade")
		end
		-- wartość statystyki przy każdej ocenie, do której koło dojdzie (z planów celów)
		local wartosci = {}
		for _, x in ipairs(s.cele or {}) do
			wartosci[x.ocena] = x.potem
		end
		local wy = wyglad(s.id)
		task.spawn(function()
			local ok, blad = pcall(KoloOcen.pokaz, ctx.scena, {
				przebieg = w.przebieg or {},
				cel = c.ocena,
				obecna = w.obecna or s.ocena,
				sukces = w.sukces == true,
				nazwa = SKROT[s.id] or s.id,
				skrot = SKROT[s.id] or s.id,
				kolor = if wy then Color3.fromHex(wy.hex) else nil,
				ikonaStat = wy,
				teraz = w.teraz or s.wartosc,
				potem = w.potem or c.potem,
				wartosci = wartosci,
				procent = s.id == "tarcza",
				kosztRolki = w.kosztRolki or plan.kosztRolki,
				ikony = { KuzniaPoswiata = L.Icons.KuzniaPoswiata, KuzniaRozblysk = L.Icons.KuzniaRozblysk, Rybka = Kit.Menu.Rybka },
			}, function()
				if w.sukces and w.przedmiot and ctx.ekwipunek then
					ctx.ekwipunek.zKuzni(w.przedmiot)
				end
				ctx.zajete(false)
				odswiez()
			end)
			if not ok then
				warn("[OknoUlepszania] " .. tostring(blad))
				ctx.zajete(false)
				odswiez()
			end
		end)
	end)

	return { odswiez = odswiez }
end

return M
