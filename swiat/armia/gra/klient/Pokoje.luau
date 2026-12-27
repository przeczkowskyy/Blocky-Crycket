--!nonstrict
-- Kocia armia: pokój, w którym stoi gracz, i jego światło. Kuchnia i Łazienka mają te same wymiary, więc podmieniamy tylko
-- folder „Wystroj”; tory, bramy, tablice i zderzenia zostają. Zmiana jest lokalna: każdy widzi swój świat.
local RS = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")
local D = require(RS:WaitForChild("Armia"):WaitForChild("Dane"))
local E = require(script.Parent.Efekty)
local P = { pokoj = "Kuchnia", swiat = 1 }
local hex, V3 = Color3.fromHex, Vector3.new
local rnd = math.random

local kuchnia = workspace:WaitForChild("Kuchnia", 20)
local wystroj: { [string]: Instance? } = { Kuchnia = kuchnia and kuchnia:FindFirstChild("Wystroj") }
local magazyn = Instance.new("Folder")
magazyn.Name = "ArmiaSchowane"
magazyn.Parent = RS
local function znajdz(nazwa: string): Instance?
	if not wystroj[nazwa] then
		local p = RS:FindFirstChild("ArmiaPokoje")
		local x = p and p:FindFirstChild(nazwa)
		wystroj[nazwa] = x and x:FindFirstChild("Wystroj")
	end
	return wystroj[nazwa]
end
local function postaw(nazwa: string)
	if nazwa == P.pokoj then return end
	local nowy, stary = znajdz(nazwa), wystroj[P.pokoj]
	if not nowy then return end
	nowy.Parent = workspace
	if stary then stary.Parent = magazyn end
	P.pokoj = nazwa
end

------------------------------------------------------------------ światło
local barwa = Lighting:FindFirstChild("Barwa")
local SWIATLA = {
	dzien = { Ambient = Lighting.Ambient, Brightness = Lighting.Brightness, ColorShift_Top = Lighting.ColorShift_Top, ExposureCompensation = Lighting.ExposureCompensation, barwa = barwa and barwa.TintColor or hex("#FFFAF4") },
	noc = { Ambient = hex("#5B5C9C"), Brightness = 1.15, ColorShift_Top = hex("#8FA8FF"), ExposureCompensation = 0.12, barwa = hex("#DDE2FF") },
	lazienka = { Ambient = hex("#70819A"), Brightness = 1.85, ColorShift_Top = hex("#E3F7FF"), ExposureCompensation = -0.2, barwa = hex("#F2FBFF") },
	ogrod = { Ambient = hex("#8C9C84"), Brightness = 2.1, ColorShift_Top = hex("#FFF0BE"), ExposureCompensation = -0.15, barwa = hex("#FFFDF0") },
	klinika = { Ambient = hex("#8C86A2"), Brightness = 1.75, ColorShift_Top = hex("#FFE9F4"), ExposureCompensation = -0.16, barwa = hex("#FFF6FC") },
	sen = { Ambient = hex("#7566C4"), Brightness = 1.25, ColorShift_Top = hex("#C9A2FF"), ExposureCompensation = 0.06, barwa = hex("#EADBFF") },
}
local jest = "dzien"
-- przy bossie robi się ciemniej i cieplej, żeby walka wyglądała inaczej niż zwykła baza
local function swiatlo(nazwa: string, boss: boolean, czas: number?)
	local kl = nazwa .. (if boss then "!" else "")
	if kl == jest then return end
	jest = kl
	local s = SWIATLA[nazwa] or SWIATLA.dzien
	local amb, bar = s.Ambient, s.barwa
	if boss then amb, bar = amb:Lerp(hex("#4A2A5E"), 0.42), bar:Lerp(hex("#FFD3E0"), 0.45) end
	local t = TweenInfo.new(czas or 0.8)
	TweenService:Create(Lighting, t, { Ambient = amb, OutdoorAmbient = amb, Brightness = s.Brightness * (if boss then 0.82 else 1), ColorShift_Top = s.ColorShift_Top, ExposureCompensation = s.ExposureCompensation }):Play()
	if barwa then TweenService:Create(barwa, t, { TintColor = bar }):Play() end
end

-- siatki i obrazy drugiego pokoju wczytane zawczasu, żeby po zasłonie nic nie wskakiwało
local gotowe = {}
function P.przygotuj(nazwa: string?)
	if not nazwa or gotowe[nazwa] then return end
	local w = znajdz(nazwa)
	if not w then return end
	gotowe[nazwa] = true
	task.spawn(function() pcall(function() game:GetService("ContentProvider"):PreloadAsync({ w }) end) end)
end
-- następny świat wczytuje się po cichu, gdy do jego pierwszej bazy zostały najwyżej cztery
function P.nastepny(rekord: number)
	local s = D.SWIATY[D.swiat(rekord + 5)]
	if s and s.od <= D.OSTATNI and s.pokoj ~= "Kuchnia" then P.przygotuj(s.pokoj) end
end
-- pokój i światło bazy; walka = false: ten sam świat widziany z domu
function P.dla(etap: number, walka: boolean?)
	local nr = D.swiat(etap)
	local s = D.SWIATY[nr]
	P.swiat, P.sen = nr, D.pietro(etap) ~= nil
	postaw(s.pokoj)
	swiatlo(if P.sen then "sen" else s.swiatlo, walka == true and D.opis(etap).boss ~= nil)
	return s
end

-- w łazience w powietrzu zawsze płyną bańki, w ogrodzie pyłek i płatki, a we śnie fioletowe iskry
local t = 0
function P.krok(dt: number, przy: Vector3?)
	if (P.pokoj ~= "Lazienka" and P.pokoj ~= "Ogrod" and not P.sen) or not przy then return end
	t -= dt
	if t > 0 then return end
	t = 0.35
	if P.sen then
		E.pyl(if rnd() < 0.7 then "pylek" else "gwiazdki", przy + V3((rnd() - 0.5) * 66, 3 + rnd() * 17, -6 - rnd() * 50), { skala = 1 + rnd() * 0.8, kolor = Color3.fromHSV(0.68 + rnd() * 0.2, 0.4, 1) })
		return
	end
	if P.pokoj == "Ogrod" then
		E.pyl(if rnd() < 0.6 then "pylek" else "platki", przy + V3((rnd() - 0.5) * 70, 4 + rnd() * 16, -6 - rnd() * 54), { skala = 0.9 + rnd() * 0.7 })
		return
	end
	E.pyl("banki", przy + V3((rnd() - 0.5) * 60, 1 + rnd() * 9, -10 - rnd() * 46), { skala = 1 + rnd(), ile = 0.5 })
end
return P
