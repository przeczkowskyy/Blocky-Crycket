--!nonstrict
-- Kocia armia: dźwięki i muzyka z oficjalnej biblioteki Roblox.
-- Droga dźwięku: odtwarzacz → suwak grupy → sprężarka → głośność całości → ogranicznik → głośnik.
-- Głośność mierzymy z nagrania (testy/studio/glosnosc.py): dom ok. -23 dB, walka ok. -19, największa odsłona ok. -12 i zero obciętych próbek, bo telefon na przesterze trzeszczy.
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local ContentProvider = game:GetService("ContentProvider")
local DANE = require(script.Parent.DaneDzwiekow) :: any
local Dz = { wlaczone = true, muzykaWl = true }
local rnd, clock, min = math.random, os.clock, math.min

local korzen = Instance.new("Folder")
korzen.Name = "Armia"
korzen.Parent = SoundService
local wyjscie = Instance.new("AudioDeviceOutput")
wyjscie.Parent = korzen
local function przewod(z, na, wejscie: string?)
	local w = Instance.new("Wire")
	w.SourceInstance, w.TargetInstance = z, na
	if wejscie then w.TargetName = wejscie end
	w.Parent = korzen
	return w
end
local function klocek(klasa: string, nazwa: string, wlasnosci, na)
	local f: any = Instance.new(klasa :: any)
	f.Name = nazwa
	for k, v in wlasnosci do f[k] = v end
	f.Parent = korzen
	przewod(f, na)
	return f
end
local GL_EFEKTY, GL_MUZYKA = 0.8, 0.5
local ogranicznik = klocek("AudioLimiter", "Ogranicznik", { MaxLevel = -1.5, Release = 0.12 }, wyjscie)
local calosc = klocek("AudioFader", "Calosc", { Volume = 1.35 }, ogranicznik)
-- kilka wybuchów naraz: sprężarka zbija szczyty, więc duża scena jest pełna, a nie przesterowana
local scisk = klocek("AudioCompressor", "Scisk", { Threshold = -12, Ratio = 2.5, Attack = 0.004, Release = 0.12 }, calosc)
-- muzyka sama ustępuje głośnym efektom i wraca po pół sekundy
local ustep = klocek("AudioCompressor", "Ustep", { Threshold = -20, Ratio = 2, Attack = 0.03, Release = 0.5 }, calosc)
local efekty = klocek("AudioFader", "Efekty", { Volume = GL_EFEKTY }, scisk)
local muzyka = klocek("AudioFader", "Muzyka", { Volume = GL_MUZYKA }, ustep)
przewod(efekty, ustep, "Sidechain")

local function odtwarzacz(numer, cel)
	local a = Instance.new("AudioPlayer")
	a.Asset = "rbxassetid://" .. string.format("%d", numer)
	a.Parent = korzen
	przewod(a, cel)
	return a
end
-- każdy wariant dźwięku ma do trzech odtwarzaczy; drugi i trzeci powstają dopiero, gdy pierwszy jeszcze gra
local gotowe: { [string]: any } = {}
local function wariant(nazwa, i)
	local kl = nazwa .. i
	local g = gotowe[kl]
	if not g then
		g = { d = DANE.dzwieki[nazwa][i], l = {}, nr = 0 }
		g.l[1] = odtwarzacz(g.d[1], efekty)
		gotowe[kl] = g
	end
	return g
end
local ostatnio, ostW = {}, {}
-- o: glosnosc, tempo, co (najmniejszy odstęp w sekundach)
function Dz.graj(nazwa: string, o)
	if not Dz.wlaczone then return end
	local w = DANE.dzwieki[nazwa]
	if not w then return end
	local t = clock()
	if t - (ostatnio[nazwa] or 0) < (o and o.co or 0.045) then return end
	ostatnio[nazwa] = t
	local i = if #w > 1 then rnd(#w) else 1
	if i == ostW[nazwa] and #w > 1 then i = i % #w + 1 end
	ostW[nazwa] = i
	local g = wariant(nazwa, i)
	g.nr = g.nr % 3 + 1
	local a = g.l[g.nr]
	if not a then
		a = odtwarzacz(g.d[1], efekty)
		g.l[g.nr] = a
	end
	if not a.IsReady then
		a = g.l[1]
		if not a.IsReady then return end
	end
	a:Stop()
	a.PlaybackRegion = NumberRange.new(g.d[2], min(g.d[3], a.TimeLength))
	a.PlaybackSpeed = o and o.tempo or 1
	a.Volume = min(3, (o and o.glosnosc or 1) * g.d[4])
	a.TimePosition = g.d[2]
	a:Play()
	return a
end
-- pierwsze odtwarzacze wszystkich dźwięków powstają podczas ładowania
function Dz.wczytaj()
	for nazwa, l in DANE.dzwieki do for i = 1, #l do wariant(nazwa, i) end end
	local l = {}
	for _, g in gotowe do table.insert(l, g.l[1]) end
	task.spawn(function() pcall(function() ContentProvider:PreloadAsync(l) end) end)
end
local utwor, ktory, sciszenie
function Dz.muzyka(nazwa: string?)
	if ktory == nazwa then return end
	ktory = nazwa
	if utwor then
		local u = utwor
		utwor = nil
		TweenService:Create(u.f, TweenInfo.new(0.6), { Volume = 0 }):Play()
		task.delay(0.7, function() u.a:Destroy(); u.f:Destroy() end)
	end
	local d = nazwa and DANE.muzyka[nazwa]
	if d then
		local f = Instance.new("AudioFader")
		f.Volume = 0
		f.Parent = korzen
		przewod(f, muzyka)
		local a = odtwarzacz(d[1], f)
		a.Looping = true
		utwor = { a = a, f = f, g = d[2] }
		task.spawn(function()
			while a.Parent and not a.IsReady do task.wait(0.1) end
			if a.Parent then
				a:Play()
				TweenService:Create(f, TweenInfo.new(0.8), { Volume = d[2] }):Play()
			end
		end)
	end
end
-- muzyka cichnie na chwilę, żeby było słychać odsłonę kota
function Dz.scisz(tak: boolean)
	if sciszenie == tak then return end
	sciszenie = tak
	TweenService:Create(muzyka, TweenInfo.new(0.4), { Volume = if not Dz.muzykaWl then 0 elseif tak then GL_MUZYKA * 0.25 else GL_MUZYKA }):Play()
end
function Dz.ustaw(dzwiek: boolean, muz: boolean)
	Dz.wlaczone, Dz.muzykaWl = dzwiek, muz
	efekty.Volume = if dzwiek then GL_EFEKTY else 0
	muzyka.Volume = if not muz then 0 elseif sciszenie then GL_MUZYKA * 0.25 else GL_MUZYKA
end
return Dz
