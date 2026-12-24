-- Dźwięk pojedynków i boiska. Wgrane nagranie „Kotki” (swiat/strzaly_dzwiek/arkusz.json) ma całe ścieżki dwóch pojedynków
-- i czterech samodzielnych strzałów. Inne pary składają się z dwóch części: strzelec do klaśnięcia bramkarza, potem ścieżka obrony.
local SoundService = game:GetService("SoundService")
local D = {}
local KOTKI = "rbxassetid://98242704767304"
local ATAK = { -- początek ścieżki i chwila kopnięcia w niej (w pojedynku kopnięcie jest w 3.10 s)
	dzwiek = { 0, 3.10 }, czas = { 31.6, 3.10 }, smok = { 43.6, 3.10 }, zycia = { 77.6, 3.10 },
}
local OBRONA = { twierdza = { Obrona = 43.6, Gol = 60.6 }, fala = { Obrona = 77.6, Gol = 94.6 }, tytan = { Obrona = 43.6, Gol = 60.6 } }
local PELNE = { smok = "twierdza", zycia = "fala" } -- te pary mają własne, całe nagranie
local PRZEJSCIE = 2.38 -- tuż przed klaśnięciem bramkarza

local wyjscie = Instance.new("AudioDeviceOutput")
wyjscie.Name, wyjscie.Parent = "WyjscieGry", SoundService
local function glos(nazwa, numer, sila)
	local g, k = Instance.new("AudioPlayer"), Instance.new("Wire")
	g.Name, g.Asset, g.Volume = nazwa, numer, sila or 1
	k.SourceInstance, k.TargetInstance = g, wyjscie
	g.Parent, k.Parent = SoundService, g
	return g
end
local glosy = { glos("Pojedynek1", KOTKI), glos("Pojedynek2", KOTKI) }
local tup = {}
for i = 1, 3 do tup[i] = glos("Tup" .. i, "rbxasset://sounds/action_footsteps_plastic.mp3", 0) end

local plan, poprawka = nil, 0
function D.przygotuj(atak, obrona, gol) -- lista { od, do, początek ścieżki }: który kawałek nagrania gra w której chwili
	local kon = if gol then "Gol" else "Obrona"
	plan = {}
	if PELNE[atak] == obrona then
		plan[1] = { 0, 99, OBRONA[obrona][kon] }
		return
	end
	local a = ATAK[atak]
	if a then plan[1] = { 0, PRZEJSCIE, a[1] + a[2] - 3.10 } end
	table.insert(plan, { if obrona == "tytan" then 4.9 else PRZEJSCIE, 99, OBRONA[obrona][kon] })
end
local function kawalek(t)
	for i, p in plan or {} do if t >= p[1] and t < p[2] then return i, p end end
	return nil
end
function D.slychac(t)
	local i = kawalek(t)
	return i ~= nil and glosy[i].IsPlaying
end
function D.graj(t)
	local i, p = kawalek(t)
	for q, g in glosy do
		if q ~= i then
			if g.IsPlaying then -- poprzedni kawałek szybko cichnie
				g.Volume = math.max(0, g.Volume - 0.12)
				if g.Volume <= 0 then g:Stop() end
			end
		elseif g.IsReady then
			g.Volume = math.min(1, (if g.IsPlaying then g.Volume else 0.4) + 0.2)
			local ma = p[3] + t + 0.05
			if not g.IsPlaying then
				g.TimePosition = ma
				g:Play()
			elseif math.abs(g.TimePosition - ma) > 0.08 and os.clock() - poprawka > 0.5 then
				g.TimePosition, poprawka = ma, os.clock()
			end
		end
	end
end
function D.cisza()
	for _, g in glosy do if g.IsPlaying then g:Stop() end end
end
local skok = glos("Poziom", "rbxasset://sounds/volume_slider.ogg", 0.8)
function D.poziom(i) -- nowy poziom mocy: ten sam dźwięk coraz wyżej
	if not skok.IsReady then return end
	skok.PlaybackSpeed, skok.TimePosition = 0.8 + 0.3 * i, 0
	skok:Play()
end
local nr = 0
function D.dotyk(sila) -- łapa trąca piłkę
	nr = nr % #tup + 1
	local g = tup[nr]
	if not g.IsReady then return end
	g.Volume, g.PlaybackSpeed, g.TimePosition = 0.35 * sila, 0.75 + 0.2 * math.random(), 0
	g:Play()
	task.delay(0.12, function() g:Stop() end)
end
return D
