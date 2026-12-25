-- przykładowa scena: lobby z różną liczbą slotów, boisko, plecak, sklepy
local st = { monety = 10950, sila = 1240, poziom = 7, xp = 22, xpMax = 40, buty = { but01 = true, but02 = true, but03 = true, but04 = true }, but = "but04", bramki = { bramka01 = true, bramka02 = true, bramka03 = true }, bramka = "bramka03",
	notesy = {}, skille = { dzwiek = 2, klebek = 1 }, skill = "klebek", zagroda = {}, plecak = {}, miejsca = 5, nrZagrody = 1, strefa = nil, dochod = 1450 }
local function pet(i, id, w, r) return { uid = "u" .. i, id = id, wariant = w or "zwykly", rozmiar = r or "normal", dochod = Wzory.dochod(id, w, r) } end
local W, R = { "zwykly", "zwykly", "gold", "zwykly", "rainbow", "zwykly", "diamond" }, { "normal", "small", "normal", "big", "normal", "huge", "normal", "normal", "colossal" }
for i = 1, 26 do
	local p = pet(i, Katalog.PETY[(i * 5) % 12 + 1].id, W[(i * 3) % 7 + 1], R[(i * 4) % 9 + 1])
	table.insert(if i <= 5 then st.zagroda else st.plecak, p)
end
local serwer = function(...) print("akcja", ...) return true end
Interfejs.start({ akcja = function(...) return serwer(...) end, trzymaj = function(id) print("trzymaj", id) end, slot = function(i) print("slot", i) end })
Interfejs.stan(st, st)
local hud, pokaz = Interfejs.hud, Interfejs.pokaz
local function zamknij() Interfejs.B.konteksty.Okno.Zamknij.Pressed:Fire() end
local function notesy(n)
	st.notesy = {}
	for i = 1, n do st.notesy[i] = "notes" .. (i % 3 + 1) end
	Interfejs.stan(st, { notesy = true })
end
local function bramkarze(z)
	kamera.CFrame = CFrame.lookAt(Vector3.new(0, 16, z), Vector3.new(0, 4, z - 40))
	hud:bramkarze({ { p = Vector3.new(2, 8, 0), nazwa = "Rookie Keeper", sila = 25, ma = true }, { p = Vector3.new(-7, 9, -96), nazwa = "Lucky Fortress", sila = 6000, ma = false }, { p = Vector3.new(24, 12, -150), nazwa = "Cardboard Titan", sila = 900000, ma = false } })
end
for _, e in { { "pc", 1280, 720, false }, { "tel", 640, 360, true } } do
	ekran(e[2], e[3], e[4])
	Interfejs.ekran("lobby")
	hud:rada("PRESS 1 TO TRAIN YOUR KICK")
	for _, n in { 0, 2, 8 } do
		notesy(n)
		hud:zachec(if n == 0 then nil elseif n == 2 then "OPEN GOAL SHOP" else "PEN SLOT 6", if n == 8 then 2500 else nil)
		if n == 2 then hud:zaznacz(2) end
		bramkarze(70)
		klatki(80)
		zdjecie(e[1] .. "_lobby" .. n)
	end
	hud:zaznacz(nil)
	Interfejs.ekran("boisko")
	hud:rada("MORE LUCK = RARER PETS. KEEP RUNNING!")
	for i, x in { 1, 2, 3 } do
		hud:szczescie(x, 3, if i == 1 then 1 else 2, if i == 3 then 1.83 elseif i == 1 then 1.3 else 1)
		bramkarze(90 - i * 22)
		klatki(80)
		zdjecie(e[1] .. "_boisko" .. i)
	end
	hud:bramkarze(nil)
	Interfejs.ekran("lobby")
	notesy(5)
	for _, z in { "skille", "notesy", "buty", "bramki", "pety" } do
		klatki(20)
		Interfejs.otworz("plecak", z)
		klatki(20)
		if z == "pety" then
			zdjecie(e[1] .. "_pety0")
			PG.Crycket11.okno.Rama.Lista.Kafel9.Activated:Fire()
		end
		zdjecie(e[1] .. "_" .. z)
		zamknij()
	end
	for _, z in { "buty", "notatniki" } do
		klatki(20)
		Interfejs.otworz(z)
		klatki(20)
		zdjecie(e[1] .. "_sklep_" .. z)
		zamknij()
	end
	-- lot piłki
	Interfejs.ekran("scena")
	kamera.CFrame = CFrame.lookAt(Vector3.new(0, 10, 30), Vector3.new(0, 6, 0))
	for i = 0, 100 do
		local u = i / 100
		pokaz:lot(7.4, u, Color3.fromRGB(255, 222, 96), Vector3.new(-8 + 10 * u, 3 + 6 * u, 10 - 30 * u), 3.7)
		if i == 20 or i == 45 or i == 75 or i == 100 then zdjecie(e[1] .. "_lot" .. i) end
		klatki(1)
	end
	pokaz:lot(nil)
end
