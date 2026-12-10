--!nonstrict
--[[
	KlipyKota — klipy kota w świecie odtwarzane Z DANYCH, bez KeyframeSequenceProvider i bez wgrywania animacji
	(agent Karola, 10.12.2026; blokada B4 „Animacje kota w świecie” i optymalizacja na telefon).

	Skąd dane: moduły-dzieci tego modułu (idle, chod, bieg, skok, spadanie, upadek, czar, wiwat, atak, …) —
	próbki pozy co 1/30 s przepisane z ReplicatedStorage.KotyRasSwiat.Race_Human.AnimSaves narzędziem
	tools/studio/klipy_kota_z_animsaves.py. Klipy są wspólne dla wszystkich ras (ten sam szkielet).

	Po co: KeyframeSequenceProvider:RegisterKeyframeSequence działa tylko w Studio, więc w opublikowanej grze kot
	ślizgał się bez ruchu, a ok. 91 tys. obiektów Pose / Keyframe z AnimSaves płynęło do każdego gracza na darmo.
	Tutaj pozę wpisujemy wprost w Motor6D.Transform stawów lokalnego modelu kota (jak moduł Klipy walki).

	Użycie (src/client/KotRasySwiatClient):
		local o = KlipyKota.nowy(model)        -- model: bryły kości jako dzieci, w każdej jej Motor6D do rodzica
		local t = o:tor("chod")                -- nil, gdy takiego klipu nie ma w danych
		t.Looped, t.Priority = true, Enum.AnimationPriority.Movement
		t:Play(0.14)  t:AdjustSpeed(1.2)  t:Stop(0.14)  t.Length  t.TimePosition  t.IsPlaying
	Tor zachowuje się jak AnimationTrack w zakresie, którego używa klient kota: przejście wagą przy Play / Stop,
	pierwszeństwo według Priority (wyższe przykrywa niższe; tory tego samego stopnia mieszają się wagami),
	pętla, prędkość, klip bez pętli kończy się sam (IsPlaying = false).

	Krok liczy się sam co klatkę w RunService.PreAnimation — przed PreSimulation, w którym klient kota dopisuje
	własne poprawki stawów (prawa łapa, bieg ninja). Model usunięty z gry odłącza się sam.
]]

local RunService = game:GetService("RunService")

local M = {}
local FPS = 30
local STOPIEN = {
	[Enum.AnimationPriority.Core] = 0,
	[Enum.AnimationPriority.Idle] = 1,
	[Enum.AnimationPriority.Movement] = 2,
	[Enum.AnimationPriority.Action] = 3,
	[Enum.AnimationPriority.Action2] = 4,
	[Enum.AnimationPriority.Action3] = 5,
	[Enum.AnimationPriority.Action4] = 6,
}

------------------------------------------------------------ dane klipów (wspólne dla wszystkich kotów)
local klipy: { [string]: any } = {}
local brak: { [string]: boolean } = {}

local function klip(nazwa: string, czekaj: number?): any
	local k = klipy[nazwa]
	if k == nil then
		-- na prawdziwym serwerze moduły-dzieci mogą dojść chwilę po tym module: braku nie zapamiętujemy na stałe
		local mod = script:FindFirstChild(nazwa)
		if not mod and czekaj and not brak[nazwa] then
			mod = script:WaitForChild(nazwa, czekaj)
			brak[nazwa] = mod == nil -- czekamy na dany klip tylko raz
		end
		if not (mod and mod:IsA("ModuleScript")) then
			return nil
		end
		k = false
		do
			local ok, d = pcall(require, mod)
			if ok and type(d) == "table" and type(d.klatki) == "table" then
				local klatki = table.create(#d.klatki)
				for f, w in d.klatki do
					local poza = table.create(#d.kosci)
					local i = 1
					for j, tryb in d.tryb do
						if tryb == 0 then
							poza[j] = CFrame.identity
						else
							local p = Vector3.zero
							if tryb == 2 then
								p = Vector3.new(w[i], w[i + 1], w[i + 2])
								i += 3
							end
							local r = Vector3.new(w[i], w[i + 1], w[i + 2])
							i += 3
							local kat = r.Magnitude
							poza[j] = CFrame.new(p) * (if kat > 1e-6 then CFrame.fromAxisAngle(r / kat, kat) else CFrame.identity)
						end
					end
					klatki[f] = poza
				end
				k = { nazwa = nazwa, dl = d.dl, dlugosc = d.dl / FPS, petla = d.petla == true, kosci = d.kosci, klatki = klatki }
			else
				warn("[KlipyKota] klip " .. nazwa .. " nie wczytał się: " .. tostring(d))
			end
		end
		klipy[nazwa] = k
	end
	return k or nil
end

------------------------------------------------------------ tor (jak AnimationTrack)
local Tor = {}
Tor.__index = Tor
local kolejnosc = 0

function Tor:Play(przejscie: number?, waga: number?, predkosc: number?)
	kolejnosc += 1
	self._nr = kolejnosc
	self.IsPlaying = true
	self.TimePosition = 0
	self.Speed = predkosc or 1
	self:AdjustWeight(waga or 1, przejscie)
end

function Tor:Stop(przejscie: number?)
	self.IsPlaying = false
	self:AdjustWeight(0, przejscie)
end

function Tor:AdjustSpeed(predkosc: number?)
	self.Speed = predkosc or 1
end

function Tor:AdjustWeight(waga: number?, przejscie: number?)
	local czas = przejscie or 0.1
	self._cel = waga or 1
	if czas <= 0 then
		self._waga = self._cel
	else
		self._tempoWagi = math.max(math.abs(self._cel - self._waga), 1e-3) / czas
	end
end

------------------------------------------------------------ odtwarzacz jednego kota
local Odtwarzacz = {}
Odtwarzacz.__index = Odtwarzacz

local wszystkie: { any } = {}
local polaczenie: RBXScriptConnection? = nil

local function wedlugStopnia(a: any, b: any): boolean
	local sa, sb = STOPIEN[a.Priority] or 3, STOPIEN[b.Priority] or 3
	if sa ~= sb then
		return sa < sb
	end
	return a._nr < b._nr
end

function Odtwarzacz:tor(nazwa: string): any
	local t = self.tory[nazwa]
	if t then
		return t
	end
	local k = klip(nazwa, 2)
	if not k then
		return nil
	end
	local stawy = table.create(#k.kosci)
	for j, kosc in k.kosci do
		stawy[j] = self.stawy[kosc] or false
	end
	t = setmetatable({
		Name = nazwa, Length = k.dlugosc, Looped = k.petla, Priority = Enum.AnimationPriority.Action,
		IsPlaying = false, TimePosition = 0, Speed = 1,
		_waga = 0, _cel = 0, _tempoWagi = 10, _nr = 0, _klip = k, _stawy = stawy,
	}, Tor)
	self.tory[nazwa] = t
	return t
end

-- złóż tory jednego stopnia (średnia ważona) na to, co dały stopnie niższe
local function zamknijStopien(wynik: { [Motor6D]: CFrame }, suma: { [Motor6D]: CFrame }, wagi: { [Motor6D]: number })
	for staw, cf in suma do
		local w = math.min(1, wagi[staw])
		local dotad = wynik[staw]
		wynik[staw] = if w >= 1 then cf else (dotad or CFrame.identity):Lerp(cf, w)
	end
	table.clear(suma)
	table.clear(wagi)
end

function Odtwarzacz:krok(dt: number)
	local aktywne = self._aktywne
	table.clear(aktywne)
	for _, t in self.tory do
		if t._waga ~= t._cel then
			local d = t._tempoWagi * dt
			t._waga = if t._waga < t._cel then math.min(t._cel, t._waga + d) else math.max(t._cel, t._waga - d)
		end
		if t.IsPlaying or t._waga > 0 then
			local czas = t.TimePosition + dt * t.Speed
			if t.Looped then
				if t.Length > 0 then
					czas %= t.Length
				end
			elseif czas >= t.Length then
				czas = t.Length
				if t.IsPlaying and t.Speed > 0 then
					t:Stop(0.1) -- klip bez pętli doszedł do końca
				end
			elseif czas < 0 then
				czas = 0
			end
			t.TimePosition = czas
			if t._waga > 0 then
				table.insert(aktywne, t)
			end
		end
	end
	table.sort(aktywne, wedlugStopnia)
	local wynik, suma, wagi = self._wynik, self._suma, self._wagi
	table.clear(wynik)
	local stopien = nil
	for _, t in aktywne do
		local st = STOPIEN[t.Priority] or 3
		if stopien ~= nil and st ~= stopien then
			zamknijStopien(wynik, suma, wagi)
		end
		stopien = st
		local k = t._klip
		local f = t.TimePosition * FPS
		local i0 = math.floor(f)
		local u = f - i0
		if i0 >= k.dl then
			i0, u = k.dl, 0
		end
		local a = k.klatki[i0 + 1]
		local b = k.klatki[i0 + 2] or (if t.Looped then k.klatki[1] else a)
		local w = t._waga
		for j, staw in t._stawy do
			if staw then
				local cf = if u > 1e-4 then a[j]:Lerp(b[j], u) else a[j]
				local dotad = suma[staw]
				if dotad then
					local razem = wagi[staw] + w
					suma[staw] = dotad:Lerp(cf, w / razem)
					wagi[staw] = razem
				else
					suma[staw] = cf
					wagi[staw] = w
				end
			end
		end
	end
	zamknijStopien(wynik, suma, wagi)
	local pisane = self._pisane
	for staw in pisane do
		if not wynik[staw] then
			staw.Transform = CFrame.identity
			pisane[staw] = nil
		end
	end
	for staw, cf in wynik do
		staw.Transform = cf
		pisane[staw] = true
	end
end

function Odtwarzacz:zniszcz()
	self._martwy = true
end

local function petla(dt: number)
	for i = #wszystkie, 1, -1 do
		local o = wszystkie[i]
		local wGrze = o.model:IsDescendantOf(game)
		o._byl = o._byl or wGrze
		if o._martwy or (o._byl and not wGrze) then
			table.remove(wszystkie, i)
		elseif wGrze then
			o:krok(dt)
		end
	end
	if #wszystkie == 0 and polaczenie then
		polaczenie:Disconnect()
		polaczenie = nil
	end
end

-- Czy są dane klipów (klient kota wybiera wtedy tę drogę zamiast Animatora). Czeka chwilę na replikację modułów.
function M.gotowe(): boolean
	return klip("idle", 10) ~= nil
end

function M.nowy(model: Model): any
	-- klatki źródłowe w klonie kota są tu niepotrzebne (w Studio wzór rasy je ma: ok. 10 tys. obiektów na klon)
	local zb = model:FindFirstChild("AnimSaves")
	if zb then
		zb:Destroy()
	end
	-- Animator w klonie nie gra tu żadnych ścieżek; usuwamy go, żeby nic poza nami nie pisało w Transform stawów
	local ac = model:FindFirstChildOfClass("AnimationController")
	local animator = ac and ac:FindFirstChildOfClass("Animator")
	if animator then
		animator:Destroy()
	end
	local self = setmetatable({
		model = model, tory = {}, stawy = {},
		_aktywne = {}, _wynik = {}, _suma = {}, _wagi = {}, _pisane = {}, _byl = false, _martwy = false,
	}, Odtwarzacz)
	for _, c in model:GetChildren() do
		if c:IsA("BasePart") then
			local m = c:FindFirstChildOfClass("Motor6D")
			if m then
				self.stawy[c.Name] = m
			end
		end
	end
	table.insert(wszystkie, self)
	if not polaczenie then
		polaczenie = RunService.PreAnimation:Connect(petla)
	end
	return self
end

return M
