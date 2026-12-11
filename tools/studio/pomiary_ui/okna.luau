-- Pomiar otwierania okien (klient, Play), wersja 2: dla każdego okna lista obrazków spóźnionych (niewczytane po >= PROG ms
-- od pokazania) razem z nazwą obiektu, lista wszystkich widocznych obrazków, czasy i najdłuższa klatka.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local H = game:GetService("HttpService")
local pg = Players.LocalPlayer.PlayerGui
local hud = RS:FindFirstChild("HUDButtonPressed")
local OKNA = __OKNA__
local CZAS = __CZAS__
local PROG = 0.09
local function widoczny(o, g)
	local x = o
	while x and x ~= g do
		if x:IsA("GuiObject") and not x.Visible then return false end
		x = x.Parent
	end
	return true
end
local function obrazki(g)
	local w = {}
	for _, o in g:GetDescendants() do
		if (o:IsA("ImageLabel") or o:IsA("ImageButton")) and o.Image ~= "" and widoczny(o, g) then table.insert(w, o) end
	end
	return w
end
local wynik = {}
for _, para in OKNA do
	local przycisk, nazwaGui = para[1], para[2]
	local w = { przycisk = przycisk, gui = nazwaGui }
	local przed = {}
	for _, g in pg:GetChildren() do
		if g:IsA("ScreenGui") then przed[g] = g.Enabled end
	end
	local t0 = os.clock()
	hud:Fire(przycisk)
	local g, tOtw = nil, nil
	local maxDt, ostatniT = 0, t0
	local koniec = t0 + CZAS
	local tGotowe, tElementy, ostN, ostObr = nil, nil, -1, -1
	local pozne, przebieg = nil, {}
	while os.clock() < koniec do
		RunService.RenderStepped:Wait()
		local t = os.clock()
		maxDt = math.max(maxDt, t - ostatniT)
		ostatniT = t
		if not g then
			if nazwaGui and pg:FindFirstChild(nazwaGui) and pg[nazwaGui].Enabled then
				g = pg[nazwaGui]
			elseif not nazwaGui then
				for _, x in pg:GetChildren() do
					if x:IsA("ScreenGui") and x.Enabled and przed[x] ~= true and x.Name ~= "PodgrzewanieGrafik" then g = x break end
				end
			end
			if g then w.gui = g.Name tOtw = t w.otwarcie_ms = math.floor((t - t0) * 1000) end
		end
		if g then
			local lista = obrazki(g)
			local nie = 0
			for _, o in lista do if not o.IsLoaded then nie += 1 end end
			local n = #g:GetDescendants()
			if n ~= ostN then ostN = n tElementy = t - t0 end
			if #lista ~= ostObr then ostObr = #lista w.zmiana_liczby_obrazkow_ms = math.floor((t - t0) * 1000) end
			if nie == 0 and not tGotowe then tGotowe = t - t0 end
			if nie > 0 then tGotowe = nil end
			if not w.wszystkie then
				local zb, wsz = {}, {}
				for _, o in lista do if not zb[o.Image] then zb[o.Image] = true table.insert(wsz, o.Image) end end
				w.wszystkie = wsz
			end
			if not pozne and t - tOtw >= PROG then
				pozne = {}
				local zb = {}
				for _, o in lista do
					if not o.IsLoaded and not zb[o.Image] then
						zb[o.Image] = true
						table.insert(pozne, { o.Image, o.Name, o.Parent and o.Parent.Name or "" })
					end
				end
				w.po_progu = { ms = math.floor((t - t0) * 1000), obrazkow = #lista, niewczytanych = nie }
			end
			local ost = przebieg[#przebieg]
			if not ost or ost[2] ~= #lista or ost[3] ~= nie or ost[4] ~= n then
				if #przebieg < 30 then table.insert(przebieg, { math.floor((t - t0) * 1000), #lista, nie, n }) end
			end
		end
	end
	w.pozne = pozne or {}
	w.wszystkie_wczytane_ms = tGotowe and math.floor(tGotowe * 1000) or -1
	w.ostatnia_zmiana_liczby_elementow_ms = tElementy and math.floor(tElementy * 1000) or -1
	w.najdluzsza_klatka_ms = math.floor(maxDt * 1000)
	w.przebieg = przebieg
	if g and g.Enabled then hud:Fire(przycisk) end
	task.wait(0.7)
	if g and g.Enabled then
		w.nie_zamknelo_sie = true
		local zam = g:FindFirstChild("CloseButton", true)
		g.Enabled = false
	end
	table.insert(wynik, w)
end
return H:JSONEncode(wynik)
