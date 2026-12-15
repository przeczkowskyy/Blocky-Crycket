-- Test kolejności wczytania EQ po ponownym wejściu (playtest #38, 15.12.2026). Uruchamiać w trybie Edit (bez Play):
--   python tools/studio_mcp.py luau tools/studio/test_eq_ponowne_wejscie.luau
-- Bierze WDROŻONY StarterPlayer.StarterPlayerScripts.Client.EkwipunekStan (każdy scenariusz na świeżej kopii modułu,
-- więc stan się nie miesza), niczego nie zostawia w miejscu i nie rusza żadnego zapisu.
-- Sprawdza: oferta kowala z „zalozone” (strój bez zapisu = wszystkie posiadane przedmioty) nie wypycha ze slotu
-- założonego egzemplarza kuźni — ani gdy kuźnia wczytała się pierwsza, ani gdy oferta przyszła pierwsza i potem
-- jeszcze raz (nieaktualna); pusty slot nadal dostaje przedmiot kowala.
local RS = game:GetService("ReplicatedStorage")
local zrodlo = game:GetService("StarterPlayer").StarterPlayerScripts:FindFirstChild("Client")
zrodlo = zrodlo and zrodlo:FindFirstChild("EkwipunekStan")
assert(zrodlo and zrodlo:IsA("ModuleScript"), "brak StarterPlayerScripts.Client.EkwipunekStan")
local Items = require(RS:WaitForChild("Shared"):WaitForChild("Items"))

-- przedmiot kowala w slocie Chest, który EQ zna z Shared.Items (wtedy zKowala go nie odrzuca jako „stary”)
local kowalChest, kowalHelm
for id, d in pairs(Items) do
	if type(d) == "table" and d.slot == "Chest" and not kowalChest then
		kowalChest = id
	elseif type(d) == "table" and d.slot == "Helmet" and not kowalHelm then
		kowalHelm = id
	end
end
assert(kowalChest and kowalHelm, "brak przedmiotów Chest/Helmet w Shared.Items")

local function nowyStan()
	local kopia = zrodlo:Clone()
	kopia.Parent = zrodlo.Parent -- require potrzebuje rodzica tylko dla script.Parent; moduł go nie używa
	local S = require(kopia)
	kopia:Destroy()
	return S
end

local function oferta(stanChest, stanHelm)
	return {
		{ id = kowalChest, nazwa = "Kowal Chest", slot = "Chest", stan = stanChest, cena = 10, stopien = "las" },
		{ id = kowalHelm, nazwa = "Kowal Helm", slot = "Helmet", stan = stanHelm, cena = 10, stopien = "las" },
	}
end

local EGZ = { uid = "test38_chest", id = kowalChest, nazwa = "Forged Chest", slot = "Chest", rzadkosc = "Epic",
	staty = { pancerz = 50 }, zalozony = true }

-- to samo co KuzniaSerwer.wczytajDoEkwipunku dla założonego egzemplarza
local function wczytajKuznie(S)
	local uid = S.zKuzni(table.clone(EGZ), true)
	assert(uid == EGZ.uid, "zKuzni nie przyjął egzemplarza")
	if S.equip.Slot_Chest ~= uid then
		S.wyjmij(uid)
		local tam = S.equip.Slot_Chest
		S.equip.Slot_Chest = uid
		if tam then
			S.doPlecaka(tam)
		end
	end
end

local wyniki, bledy = {}, 0
local function sprawdz(nazwa, warunek, opis)
	table.insert(wyniki, (if warunek then "OK   " else "BŁĄD ") .. nazwa .. (if warunek then "" else " — " .. opis))
	if not warunek then
		bledy += 1
	end
end

-- A) kuźnia pierwsza, potem oferta z „zalozone” w tym samym slocie
do
	local S = nowyStan()
	wczytajKuznie(S)
	S.zKowala(oferta("zalozone", "zalozone"))
	sprawdz("A: egzemplarz zostaje w Slot_Chest", S.equip.Slot_Chest == EGZ.uid, "Slot_Chest = " .. tostring(S.equip.Slot_Chest))
	sprawdz("A: przedmiot kowala w plecaku", (S.gdzieJest(kowalChest)) == "bag", "gdzie = " .. tostring((S.gdzieJest(kowalChest))))
	sprawdz("A: slot do poprawy stroju", S.strojDoPoprawy.Chest == true, "strojDoPoprawy.Chest = " .. tostring(S.strojDoPoprawy.Chest))
	sprawdz("A: pusty Helmet dostaje kowala", S.equip.Slot_Helmet == kowalHelm, "Slot_Helmet = " .. tostring(S.equip.Slot_Helmet))
end

-- B) oferta pierwsza, potem kuźnia, potem jeszcze raz nieaktualna oferta (strój sprzed „zdejmij”)
do
	local S = nowyStan()
	S.zKowala(oferta("zalozone", "masz"))
	sprawdz("B: kowal najpierw w Slot_Chest", S.equip.Slot_Chest == kowalChest, "Slot_Chest = " .. tostring(S.equip.Slot_Chest))
	wczytajKuznie(S)
	sprawdz("B: kuźnia przejmuje Slot_Chest", S.equip.Slot_Chest == EGZ.uid, "Slot_Chest = " .. tostring(S.equip.Slot_Chest))
	S.zKowala(oferta("zalozone", "masz"))
	sprawdz("B: nieaktualna oferta nie wypycha egzemplarza", S.equip.Slot_Chest == EGZ.uid,
		"Slot_Chest = " .. tostring(S.equip.Slot_Chest))
	local ile = 0
	for _, v in pairs(S.bag.Armor) do
		if v == kowalChest then
			ile += 1
		end
	end
	sprawdz("B: przedmiot kowala raz w plecaku", ile == 1, "sztuk w plecaku = " .. ile)
	S.zKowala(oferta("masz", "masz"))
	sprawdz("B: po poprawie stroju nic się nie rusza", S.equip.Slot_Chest == EGZ.uid and S.equip.Slot_Helmet == nil,
		"Slot_Chest = " .. tostring(S.equip.Slot_Chest) .. ", Slot_Helmet = " .. tostring(S.equip.Slot_Helmet))
end

-- C) bez egzemplarza: „zalozone” kowala zakłada się jak dotąd
do
	local S = nowyStan()
	S.zKowala(oferta("zalozone", "zalozone"))
	sprawdz("C: kowal w Slot_Chest", S.equip.Slot_Chest == kowalChest, "Slot_Chest = " .. tostring(S.equip.Slot_Chest))
	sprawdz("C: bez poprawy stroju", next(S.strojDoPoprawy) == nil, "strojDoPoprawy niepuste")
end

local tekst = table.concat(wyniki, "\n") .. "\n" .. (if bledy == 0 then "WSZYSTKO OK" else bledy .. " BŁĘDÓW")
print(tekst)
return tekst
