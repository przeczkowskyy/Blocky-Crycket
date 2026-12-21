--!strict
-- Film: odtwarzacz ujęć zapowiedzi „In this town” (klient, tryb Play w osobnym miejscu filmowym).
-- Wszystko płynie z jednego zegara filmu: t = (os.clock() - t0) * skala. Skala < 1 = nagrywanie w zwolnieniu
-- (np. 0,5 → film jest dwa razy wolniejszy niż w gotowym klipie; składanie klatek przyspiesza go z powrotem).
-- Kamera jest obrócona o 90° wokół osi patrzenia, więc poziome nagranie Studio po obróceniu daje pion
-- w natywnej rozdzielczości (ok. 1104 × 2544 zamiast powiększania wycinka 620 × 1104).
-- Znacznik w prawym dolnym rogu ekranu: magenta przed startem, zielony od t = 0 — po nim skladaj.py
-- odnajduje początek ujęcia w nagraniu. Róg wypada w części kadru, którą i tak przycinamy.
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")

local Film = {}

export type KluczKamery = { t: number, poz: Vector3, cel: Vector3, fov: number?, przechyl: number? }
export type Zdarzenie = { t: number, fn: (number) -> (), zrobione: boolean? }

local kamera = workspace.CurrentCamera
local znacznik: Frame? = nil
local polaczenie: RBXScriptConnection? = nil

Film.skala = 0.5
Film.pion = true            -- obrót kamery do pionu
Film.obrotPionu = -90       -- stopnie; znak ustalony próbą (patrz README)

local function wygladz(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
Film.wygladz = wygladz

local function wygladzWyjscie(x: number): number
	x = math.clamp(x, 0, 1)
	return 1 - (1 - x) * (1 - x)
end
Film.wygladzWyjscie = wygladzWyjscie

local function wygladzWejscie(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x
end
Film.wygladzWejscie = wygladzWejscie

-- Catmull-Rom (wektor albo liczba) między b i c, u ∈ [0, 1]
local function cr(a: any, b: any, c: any, d: any, u: number): any
	local u2, u3 = u * u, u * u * u
	return ((b * 2) + (c - a) * u + (a * 2 - b * 5 + c * 4 - d) * u2 + (b * 3 - a - c * 3 + d) * u3) * 0.5
end

-- Pozycja kamery w chwili t z listy kluczy. `gladko` = krzywa przez wszystkie klucze, inaczej odcinki z wygładzeniem
function Film.kameraW(klucze: { KluczKamery }, t: number, gladko: boolean?): (Vector3, Vector3, number, number)
	local n = #klucze
	if n == 1 or t <= klucze[1].t then
		local k = klucze[1]
		return k.poz, k.cel, k.fov or 40, k.przechyl or 0
	end
	if t >= klucze[n].t then
		local k = klucze[n]
		return k.poz, k.cel, k.fov or 40, k.przechyl or 0
	end
	local i = 1
	while i < n and klucze[i + 1].t < t do
		i += 1
	end
	local b, c = klucze[i], klucze[i + 1]
	local u = (t - b.t) / math.max(1e-6, c.t - b.t)
	local fovB, fovC = b.fov or 40, c.fov or 40
	local prB, prC = b.przechyl or 0, c.przechyl or 0
	if gladko and n > 2 then
		local a = klucze[math.max(1, i - 1)]
		local d = klucze[math.min(n, i + 2)]
		return cr(a.poz, b.poz, c.poz, d.poz, u), cr(a.cel, b.cel, c.cel, d.cel, u), fovB + (fovC - fovB) * u,
			prB + (prC - prB) * u
	end
	local w = wygladz(u)
	return b.poz:Lerp(c.poz, w), b.cel:Lerp(c.cel, w), fovB + (fovC - fovB) * w, prB + (prC - prB) * w
end

-- Wstrząs: suma sinusów o różnych częstotliwościach, wygasa liniowo. Zwraca przesunięcie w studach
local wstrzasy: { { t: number, sila: number, czas: number } } = {}
function Film.wstrzas(t: number, sila: number, czas: number)
	table.insert(wstrzasy, { t = t, sila = sila, czas = czas })
end
local function przesuniecieWstrzasu(t: number): Vector3
	local s = Vector3.zero
	for _, w in wstrzasy do
		local u = (t - w.t) / w.czas
		if u >= 0 and u <= 1 then
			local a = w.sila * (1 - u)
			s += Vector3.new(math.sin(t * 71.3 + w.t) * a, math.sin(t * 53.9 + 1.7) * a, math.sin(t * 61.1 + 4.1) * a * 0.5)
		end
	end
	return s
end

function Film.ustawKamere(poz: Vector3, cel: Vector3, fov: number, przechyl: number, t: number)
	kamera.CameraType = Enum.CameraType.Scriptable
	local p = poz + przesuniecieWstrzasu(t)
	local cf = CFrame.lookAt(p, cel)
	local obrot = przechyl + (if Film.pion then Film.obrotPionu else 0)
	kamera.CFrame = cf * CFrame.Angles(0, 0, math.rad(obrot))
	kamera.FieldOfView = fov
end

local function zrobZnacznik()
	if znacznik then
		return
	end
	local gracz = Players.LocalPlayer
	if not gracz then
		return
	end
	local gui = Instance.new("ScreenGui")
	gui.Name = "FilmZnacznik"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 1000
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(1, 1)
	f.Position = UDim2.fromScale(1, 1)
	f.Size = UDim2.fromOffset(28, 28)
	f.BorderSizePixel = 0
	f.BackgroundColor3 = Color3.fromRGB(255, 0, 255)
	f.Parent = gui
	gui.Parent = gracz:WaitForChild("PlayerGui")
	znacznik = f
end

-- Odtwarza ujęcie. `ujecie` = { czas, kamera = {klucze}, gladko?, klatka: (t) -> () , zdarzenia? }
-- `przed` = sekundy (rzeczywiste) stania w pierwszej klatce z magentą przed startem zegara
function Film.graj(ujecie: any, skala: number?, przed: number?): ()
	skala = skala or Film.skala
	przed = przed or 0.8
	zrobZnacznik()
	if polaczenie then
		polaczenie:Disconnect()
	end
	table.clear(wstrzasy)
	for _, w in ujecie.wstrzasy or {} do
		Film.wstrzas(w[1], w[2], w[3])
	end
	for _, z in ujecie.zdarzenia or {} do
		z.zrobione = false
	end
	if ujecie.przygotuj then
		ujecie.przygotuj()
	end
	Film.blad = nil
	local function klatka(t: number)
		local poz, cel, fov, pr = Film.kameraW(ujecie.kamera, t, ujecie.gladko)
		Film.ustawKamere(poz, cel, fov, pr, t)
		if ujecie.klatka then
			local ok, e = pcall(ujecie.klatka, t)
			if not ok and not Film.blad then
				Film.blad = string.format("t=%.2f: %s", t, tostring(e))
				warn("[Film] " .. Film.blad)
			end
		end
		for _, z in ujecie.zdarzenia or {} do
			if not z.zrobione and t >= z.t then
				z.zrobione = true
				task.spawn(z.fn, t)
			end
		end
	end
	if znacznik then
		znacznik.BackgroundColor3 = Color3.fromRGB(255, 0, 255)
	end
	klatka(0)
	local t0 = os.clock() + (przed :: number)
	local koniec = false
	polaczenie = RunService.PreSimulation:Connect(function()
		local t = (os.clock() - t0) * (skala :: number) + (Film.przesuniecie or 0)
		if t < 0 then
			klatka(0)
			return
		end
		if znacznik then
			znacznik.BackgroundColor3 = Color3.fromRGB(0, 255, 0)
		end
		if t > ujecie.czas + 0.25 then
			if not koniec then
				koniec = true
				if znacznik then
					znacznik.BackgroundColor3 = Color3.fromRGB(0, 0, 255)
				end
			end
			klatka(ujecie.czas + 0.25)
			return
		end
		klatka(t)
	end)
end

function Film.stop()
	if polaczenie then
		polaczenie:Disconnect()
		polaczenie = nil
	end
	zrobZnacznik()
	if znacznik then
		znacznik.BackgroundColor3 = Color3.fromRGB(255, 0, 255)
	end
end

return Film
