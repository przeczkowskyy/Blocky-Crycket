--!strict
--[[
	Biżuteria z sakiew maga w oknie EQ (Paweł 12.12.2026: „po zdobyciu mają trafiać do ekwipunku gracza w zakładkę
	z naszyjnikiem”). Serwer biżuterii (swiat/bizuteria, RemoteFunction ReplicatedStorage.Bizuteria) pamięta egzemplarze
	i to, co jest założone (po jednym na slot Amulet / Ring / Trinket); ten moduł:
	- B.zeStanu(w) — wczytuje widok "stan" do EkwipunekStan: każdy egzemplarz w plecaku (zakładka JEWELRY) albo — gdy
	  założony — w swoim slocie EQ; egzemplarze, których serwer już nie ma (połączone duplikaty), znikają;
	- B.start(Stan) — pierwsze wczytanie po wejściu i pilnowanie zmian EQ: przeciągnięcie biżuterii do slotu albo z niego
	  wysyła "zaloz" / "zdejmij", a odmowa serwera cofa egzemplarz tam, gdzie serwer go trzyma.
	StronaBizuterii woła B.zeStanu po każdym odświeżeniu (otwarcie sakwy, EQUIP na karcie), więc nowa sztuka od razu
	leży w EQ. Walka liczy premie po stronie serwera (Modyfikatory) — klient tylko pokazuje.
]]
local RS = game:GetService("ReplicatedStorage")

local B = {}

local SLOTY = { "Amulet", "Ring", "Trinket" }
local StanEq: any = nil
local naSerwerze: { [string]: string } = {} -- slot → uid założony według ostatniej odpowiedzi serwera
local gotowe = false
local wczytuje = false

local ostatnie = 0
local function wolaj(...): any
	local rf = RS:FindFirstChild("Bizuteria")
	if not (rf and rf:IsA("RemoteFunction")) then
		return { ok = false, powod = "brak_serwera" }
	end
	local w: any = nil
	for _ = 1, 3 do
		local odstep = os.clock() - ostatnie
		if odstep < 0.35 then
			task.wait(0.35 - odstep) -- serwer przyjmuje jedno zapytanie gracza na 0,3 s (limity.odstepS)
		end
		ostatnie = os.clock()
		local ok, r = pcall(rf.InvokeServer, rf, ...)
		w = if ok and type(r) == "table" then r else { ok = false, powod = "blad" }
		if w.powod ~= "za_szybko" and w.powod ~= "zajety" then
			break
		end
	end
	return w
end

local function zapamietajZalozone(z: any)
	table.clear(naSerwerze)
	if type(z) == "table" then
		for slot, uid in pairs(z) do
			if type(slot) == "string" and type(uid) == "string" then
				naSerwerze[slot] = uid
			end
		end
	end
end

-- widok "stan" z serwera biżuterii → EQ. Zwraca true, gdy coś w EQ się zmieniło.
function B.zeStanu(w: any): boolean
	local Stan = StanEq
	if not Stan or type(w) ~= "table" or w.ok ~= true or type(w.egzemplarze) ~= "table" then
		return false
	end
	wczytuje = true
	local zmiana = false
	local sa: { [string]: boolean } = {}
	for _, e in ipairs(w.egzemplarze) do
		if type(e) == "table" and type(e.uid) == "string" then
			sa[e.uid] = true
			if Stan.zBizuterii(e) then
				zmiana = true
			end
			local slotEq = "Slot_" .. tostring(e.typ)
			local gdzie, a = Stan.gdzieJest(e.uid)
			if e.zalozony then
				if not (gdzie == "equip" and a == slotEq) then
					Stan.wyjmij(e.uid)
					local tam = Stan.equip[slotEq]
					Stan.equip[slotEq] = e.uid
					if tam then
						Stan.doPlecaka(tam)
					end
					zmiana = true
				end
			elseif gdzie ~= "bag" then
				-- nie leży nigdzie (nowa sztuka) albo serwer ją zdjął: do plecaka, zakładka JEWELRY
				Stan.wyjmij(e.uid)
				Stan.doPlecaka(e.uid)
				zmiana = true
			end
		end
	end
	for _, uid in ipairs(Stan.uidyBizuterii()) do
		if not sa[uid] and Stan.usunBizuterie(uid) then
			zmiana = true
		end
	end
	zapamietajZalozone(w.zalozone)
	gotowe = true
	if Stan.ulozBizuterie() then -- Paweł 23.12.2026: od Common do Unique
		zmiana = true
	end
	if zmiana then
		Stan.zmieniono()
	end
	wczytuje = false
	return zmiana
end

function B.odswiez(): boolean
	local w = wolaj("stan")
	return B.zeStanu(w)
end

-- EQ → serwer: dla każdego slotu biżuterii porównuje to, co leży w oknie, z tym, co serwer ma jako założone
local trwa, ponownie = false, false
local function sprawdz()
	local Stan = StanEq
	if not Stan or not gotowe or wczytuje then
		return
	end
	if trwa then
		ponownie = true
		return
	end
	trwa = true
	local cofnij = false
	repeat
		ponownie = false
		for _, slot in ipairs(SLOTY) do
			local id = Stan.equip["Slot_" .. slot]
			local d = id and Stan.definicja(id)
			local chce = if d and d.bizuteria then id else nil
			if chce ~= naSerwerze[slot] then
				local w = if chce then wolaj("zaloz", chce) else wolaj("zdejmij", slot)
				if w.ok then
					zapamietajZalozone(w.zalozone)
				elseif w.powod == "nie_zalozony" then
					naSerwerze[slot] = nil
				else
					cofnij = true
				end
			end
		end
	until not ponownie
	trwa = false
	if cofnij then
		B.odswiez() -- odmowa: EQ wraca do stanu serwera
	elseif Stan.ulozBizuterie() then -- po zdjęciu albo przełożeniu sztuka wraca na miejsce swojej rzadkości
		Stan.zmieniono()
	end
end

function B.start(Stan: any)
	if StanEq then
		return
	end
	StanEq = Stan
	Stan.Zmiana.Event:Connect(function()
		task.defer(sprawdz)
	end)
	task.spawn(function()
		if not RS:WaitForChild("Bizuteria", 60) then
			return
		end
		-- zapis gracza wczytuje się chwilę po wejściu: kilka prób, aż serwer odpowie. Dopóki profil się wczytuje
		-- (StanGraczaWczytany = false; po ponownym wejściu blokada poprzedniej sesji to nawet ok. 45 s), próby się nie
		-- liczą — najwyżej 120 s (#38: wcześniej po 10 × 3 s biżuteria w ogóle nie wracała do EQ)
		local gracz = game:GetService("Players").LocalPlayer
		local t0 = os.clock()
		local proby = 0
		while proby < 10 do
			local w = wolaj("stan")
			if w.ok then
				B.zeStanu(w)
				return
			end
			if not (gracz and gracz:GetAttribute("StanGraczaWczytany") == false and os.clock() - t0 < 120) then
				proby += 1
			end
			task.wait(3)
		end
	end)
end

return B
