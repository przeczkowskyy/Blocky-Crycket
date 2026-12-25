local st = { monety = 300, sila = 1240, poziom = 7, xp = 22, xpMax = 40, buty = {}, but = nil, bramki = { bramka02 = true }, bramka = "bramka02", notesy = { "notes1", "notes1", "notes2" }, skille = { klebek = 1 }, skill = nil, zagroda = {}, plecak = {}, miejsca = 5, dochod = 0 }
for i = 1, 100 do table.insert(if i <= 5 then st.zagroda else st.plecak, { uid = "u" .. i, id = "krolik", wariant = "zwykly", rozmiar = "normal", dochod = 200 - i }) end
local dziennik, odp = {}, true
Interfejs.start({ akcja = function(...) table.insert(dziennik, table.concat({ ... }, " ")) if odp then return true, {} end return false, "Not enough coins" end, trzymaj = function(id) table.insert(dziennik, "trzymaj " .. id) end, slot = function(i) table.insert(dziennik, "slot " .. i) end })
Interfejs.stan(st, st)
local hud, pokaz, KON = Interfejs.hud, Interfejs.pokaz, Interfejs.B.konteksty
local function ost() return dziennik[#dziennik] end
local function rowne(a, b, co) if a ~= b then error(co .. ": jest " .. tostring(a) .. ", ma być " .. tostring(b), 2) end end
local G = PG.Crycket11
local L, INF = G.okno.Rama.Lista, G.okno.Rama.Info
local function zamknij() klatki(20) KON.Okno.Zamknij.Pressed:Fire() klatki(20) end
Interfejs.ekran("lobby") klatki(30)
-- sloty tylko zajęte, plecak z klawisza, dotyku i na boisku
local n = 0 for i = 1, 9 do if G.Hud.Sloty["Slot" .. i].Visible then n += 1 end end
rowne(n, 4, "sloty") rowne(G.Hud.Pasek.Size.X.Offset, 240, "pasek przy 4 slotach")
KON.Lobby.Slot3.Pressed:Fire() rowne(ost(), "slot 3", "slot")
KON.Lobby.Plecak.Pressed:Fire() rowne(G.okno.Visible, true, "plecak otwarty") rowne(G.Hud.Visible, false, "hud schowany")
rowne(INF.Guzik ~= nil, true, "opis domyślnie: zwykłe kopnięcie") zamknij() rowne(G.okno.Visible, false, "zamknięty")
Interfejs.ekran("boisko") KON.Boisko.Plecak.Pressed:Fire() rowne(G.okno.Visible, true, "plecak z boiska") zamknij() Interfejs.ekran("lobby")
-- skille: założenie, kłódka bez przycisku
Interfejs.otworz("plecak", "skille")
L.Kafel5.Activated:Fire() rowne(INF.Nazwa.Text:sub(1, 3), "???", "brakujący skill") rowne(INF:FindFirstChild("Guzik"), nil, "bez przycisku")
L.Kafel4.Activated:Fire() INF.Guzik.Activated:Fire() rowne(ost(), "zaloz skille klebek", "EQUIP skilla")
st.skill = "klebek" Interfejs.stan(st, { skill = "klebek" }) rowne(INF.Guzik.Activated ~= nil, true, "") local ile = #dziennik INF.Guzik.Activated:Fire() rowne(#dziennik, ile, "EQUIPPED nic nie robi")
-- notatniki: jeden kafelek z ×2, HOLD zamyka okno
Interfejs.otworz("plecak", "notesy") -- otwarte już: nic
KON.Okno.ZaklPrawo.Pressed:Fire() rowne(L.Kafel1.Visible and L.Kafel2.Visible and not L.Kafel3.Visible, true, "dwa rodzaje notatników")
rowne(INF.Nazwa.Text, "SCHOOL NOTEBOOK ×2", "liczba") klatki(20) INF.Guzik.Activated:Fire() rowne(ost(), "trzymaj notes1", "HOLD") rowne(G.okno.Visible, false, "HOLD zamyka")
-- puste buty
klatki(20) Interfejs.otworz("plecak", "buty") rowne(L.Pusto.Text, "NO BOOTS YET. VISIT THE SHOP!", "pusto") rowne(INF.Visible, false, "bez opisu")
-- zwierzaki: wybór, do zagrody, sprzedaż, przewijanie, ulepszenie
KON.Okno.ZaklPrawo.Pressed:Fire() KON.Okno.ZaklPrawo.Pressed:Fire()
rowne(L:FindFirstChild("Pusto"), nil, "bez pustego") rowne(INF.Zagroda.Text, "IN PEN 5/5", "zagroda")
L.Kafel7.Activated:Fire() INF.Guzik.Activated:Fire() rowne(ost(), "zagroda wstaw u7", "TO PEN") INF.Sprzedaj.Activated:Fire() rowne(ost(), "zagroda sprzedaj u7", "SELL")
INF.Najlepsze.Activated:Fire() rowne(ost(), "zagroda najlepsze", "BEST")
INF.Powieksz.Activated:Fire() rowne(ost(), "zagroda powieksz", "+1 SLOT")
st.miejsca, st.monety = 6, 50 Interfejs.stan(st, { miejsca = 6, monety = 50 }) rowne(INF.Zagroda.Text, "IN PEN 5/6", "po ulepszeniu")
ile = #dziennik INF.Powieksz.Activated:Fire() rowne(#dziennik, ile, "za mało monet") rowne(G.okno.Rama.Uwaga.Text, "YOU NEED 700 MORE PAWS", "uwaga")
st.miejsca = 20 Interfejs.stan(st, { miejsca = 20 }) ile = #dziennik INF.Powieksz.Activated:Fire() rowne(#dziennik, ile, "MAX nic nie robi")
odp = false INF.Najlepsze.Activated:Fire() rowne(G.okno.Rama.Uwaga.Text, "NOT ENOUGH COINS", "odmowa") odp = true
local sk = L.AbsoluteSize.X / 742
for _, r in { 3, 9, 13, 2, 0 } do -- przewijanie: w kadrze zawsze właściwe zwierzaki
	L.CanvasPosition = Vector2.new(0, r * 97 * sk)
	local w = {}
	for _, x in L:GetChildren() do if x.Name:sub(1, 5) == "Kafel" and x.Visible then w[math.floor((x.Position.Y.Offset - 1) / 97) * 7 + math.floor((x.Position.X.Offset - 3) / 105) + 1] = x end end
	for i = r * 7 + 1, math.min(100, r * 7 + 14) do rowne(w[i] ~= nil, true, "kafelek " .. i) w[i].Activated:Fire() INF.Guzik.Activated:Fire() rowne(ost():match("u%d+"), "u" .. i, "zwierzak " .. i) end
end
local ileInst = 0 local function licz(o) for _, d in o._dz do ileInst += 1 licz(d) end end licz(L) print("instancje listy przy 100 zwierzakach:", ileInst)
table.remove(st.plecak, 1) Interfejs.stan(st, { plecak = true }) zamknij()
-- pad: zaznaczenie wchodzi na kafelek, po kliknięciu na przycisk
ekran(1280, 720, false, true) Interfejs.otworz("plecak", "bramki") rowne(GS.SelectedObject.Name, "Kafel2", "pad: założona bramka") L.Kafel1.Activated:Fire() rowne(GS.SelectedObject.Name, "Guzik", "pad: przycisk")
INF.Guzik.Activated:Fire() st.bramka = "bramka01" Interfejs.stan(st, { bramka = true }) rowne(GS.SelectedObject.Name, "Guzik", "pad: po odświeżeniu") KON.Okno.ZaklLewo.Pressed:Fire() rowne(GS.SelectedObject.Name, "Zakl_buty", "pad: pusta zakładka") zamknij() rowne(GS.SelectedObject, nil, "pad: po zamknięciu")
Interfejs.otworz("buty") rowne(GS.SelectedObject._p.Parent.Name, "but01", "pad: sklep") zamknij() ekran(1280, 720, false)
-- otwieranie w kółko nie zostawia śmieci
local function wszystko() ileInst = 0 licz(G) return ileInst end
for _ = 1, 2 do for _, z in { "skille", "pety" } do Interfejs.otworz("plecak", z) zamknij() end Interfejs.otworz("buty") zamknij() end
local a = wszystko() for _ = 1, 6 do for _, z in { "skille", "pety" } do Interfejs.otworz("plecak", z) zamknij() end Interfejs.otworz("buty") zamknij() end rowne(wszystko(), a, "śmieci po otwieraniu")
-- lot: różna długość, liczba klatek, pominięcie, zwykłe kopnięcie
local traf = {} pokaz.naTraf = function(i, n) table.insert(traf, i) end
for _, sek in { 1, 2.5, 0.1 } do for _, w in { { 7.4, 3.7 }, { 360, 12 }, { 3, 3 }, { 1.5, 1 } } do
	traf = {} local kl = math.max(1, math.floor(sek * 60)) local pop = 0
	for i = 0, kl do pokaz:lot(w[1], i / kl, Interfejs.B.ZLOTO, Vector3.new(0, 3, -20), w[2]) klatki(1)
		local x = tonumber((G.Lot:FindFirstChildOfClass("TextLabel").Text:gsub("×", ""))) if x < pop then error("liczba spada") end pop = x end
	rowne(G.Lot:FindFirstChildOfClass("TextLabel").Text, hud.mnoznik and Interfejs.mnoznik(w[1]) or "", "koniec lotu") pokaz:lot(nil) rowne(G.Lot.Visible, false, "lot schowany")
	for i = 1, 16 do rowne(PG.Swiat["Listek" .. i].Visible, false, "listek " .. i) end
	print(("lot %.1f s, %s→%s: trafień %d, ostatnie %s"):format(sek, w[2], w[1], #traf, tostring(traf[#traf])))
end end
pokaz:lot(7.4, 0.4, nil, nil, 3.7) klatki(1) pokaz:lot(7.4, 0.5, nil, Vector3.new(0, 0, 50), 3.7) pokaz:lot(nil) -- bez miejsca piłki i piłka za kamerą
pokaz:kapsula("tasma", { szansa = 900, nazwa = "???" }, "trawa") pokaz:kapsula("wynik", { id = "jelen", wariant = "zwykly", rozmiar = "normal", dochod = 350, szansa = 900, nowy = true }) pokaz:kapsula("koniec") pokaz:kapsula("tasma", { szansa = 9, nazwa = "???" })
hud:zachec("PEN SLOT 7", 750) rowne(G.Hud.Zacheta.Visible, true, "") hud:zachec(nil) rowne(G.Hud.Zacheta.Visible, false, "zachęta schowana")
print("TEST OK")
