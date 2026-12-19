--[[
	OknoTelefon — Karol 18.12.2026 (zadanie: okna na telefonie: biżuteria, enchanter, sklep Robux). Wspólne narzędzia
	osobnego układu okien Candy na telefonie, wzorem pilota zakładki SKILLS (ZakladkaUmiejetnosci, przyjęty przez Karola).

	Okno Candy jest w pikselach ekranu projektu 1920 × 1080 i na telefonie maleje w całości (Galaxy A06 poziomo: skala
	ok. 0,32), więc na telefonie napisy mają co najmniej PX_MIN px projektu (≥ 11 px ekranu), a przyciski co najmniej
	GUZIK px projektu w obu osiach (≥ 32 px ekranu). Napisy bez TextScaled: pod UIScale okna TextScaled ścinał je do 4–8 px.

	Na komputerze nic się nie zmienia: każda zmiana układu telefonu zapamiętuje pierwotną wartość właściwości
	i T:przywroc() oddaje ją, gdy ekran wróci do komputerowego (np. symulator w Studio wyłączony w trakcie gry).

	local T = OknoTelefon.nowy()
	T:ustaw(o, { Size = ..., Position = ... })     -- zmiana z zapamiętaniem pierwotnych wartości
	T:napis(t, px, min?, props?)                    -- stały rozmiar napisu, zmniejszany do min, gdy się nie mieści;
	                                                -- przy zmianie tekstu dopasowuje się sam (póki układ telefonu trwa)
	T:przywroc()                                    -- wszystko z powrotem (komputer)
	OknoTelefon.telefon()                           -- czy ekran jest telefonem (CandyOkno.telefon())
	OknoTelefon.napisStaly(t, px, min?, props?)     -- Karol 18.12 (zadanie: kuźnia, EQ, Index na telefonie): to samo co
	                                                -- T:napis dla napisu rysowanego na nowo przy każdym odświeżeniu
	                                                -- (kafle, wiersze) — bez zapamiętywania, bo napis ginie przy przerysowaniu
]]
local RS = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")

local CandyOkno = require(RS:WaitForChild("Shared"):WaitForChild("CandyOkno")) :: any

local M = {}

M.PX = 38 -- zwykły napis na telefonie (ok. 12,6 px ekranu A06)
M.PX_MIN = 36 -- najmniejszy (ok. 11,4 px; okno na A06 ma skalę ok. 0,316, a TextBounds liczy całe piksele)
M.GUZIK = 104 -- najmniejszy bok przycisku (ok. 34 px)
-- Karol 19.12 (zadanie: czytelne napisy na telefonie — „Musimy poprawić czcionki i ich wielkość na telefonie”):
-- każdy napis układu telefonu celuje o 15% wyżej niż podany rozmiar (dopasowanie i tak zmniejsza go do pola, najniżej
-- do podanego minimum, więc nic nie wychodzi poza pole), a drobna treść (poniżej KROJ_PROG px projektu) w kroju
-- Luckiest Guy przechodzi na Fredoka — D-254: Luckiest Guy w tytułach, Fredoka w treści; Luckiest Guy w kilku px
-- zlewa się w plamy. Na komputerze bez zmian (T:przywroc oddaje krój; napisy napisStaly rysują się od nowa).
M.SKALA_NAPISOW = 1.15
M.KROJ_PROG = 48
M.FREDOKA = Font.new("rbxasset://fonts/families/FredokaOne.json")

function M.telefon(): boolean
	return CandyOkno.telefon()
end

local function czcionka(t: any): Enum.Font
	local ok, f = pcall(function()
		return t.FontFace
	end)
	local rodzina = if ok and f then tostring(f.Family) else ""
	if string.find(rodzina, "Fredoka") then
		return Enum.Font.FredokaOne
	elseif string.find(rodzina, "Luckiest") then
		return Enum.Font.LuckiestGuy
	end
	local okF, e = pcall(function()
		return t.Font
	end)
	return if okF and e and e ~= Enum.Font.Unknown then e else Enum.Font.LuckiestGuy
end

-- rozmiar w pikselach projektu (Size w przesunięciach i skali rodzica, bez UIScale)
local function bok(o: Instance?, os: string): number
	if not (o and o:IsA("GuiObject")) then
		return if os == "X" then 1920 else 1080
	end
	local s = (o :: GuiObject).Size
	local u = if os == "X" then s.X else s.Y
	if u.Scale == 0 then
		return u.Offset
	end
	return u.Offset + u.Scale * bok(o.Parent, os)
end
M.bok = bok

-- największy rozmiar od px w dół do min, przy którym tekst mieści się w polu napisu (wspólne dla T:dopasuj i napisStaly)
function M._rozmiar(t: Instance, px: number, min: number)
	local l = t :: any
	local w = bok(l, "X") * 0.95 - 2 -- zapas: napis na ekranie bywa o kilka % szerszy niż GetTextSize
	local h = bok(l, "Y")
	if l.AutomaticSize == Enum.AutomaticSize.X or l.AutomaticSize == Enum.AutomaticSize.XY then
		w = 1e5
	end
	local r = px
	local f = czcionka(l)
	while r > min do
		local v = TextService:GetTextSize(l.Text, r, f, Vector2.new(if l.TextWrapped then w else 1e5, 1e5))
		if v.X <= w and (h <= 0 or v.Y <= h + 2) then
			break
		end
		r -= 1
	end
	l.TextSize = r
	-- Karol 19.12 (zadanie: czytelne napisy na telefonie): rozmiar pola liczony z Size bywa za duży (proporcje rodzica,
	-- listy), więc na koniec docisk według prawdziwego TextFits silnika — od razu i po klatce, gdy pole ma już rozmiar
	-- (tylko gdy pole ma już rozmiar na ekranie — okno schowane może mieć 0 × 0 i wtedy TextFits nic nie znaczy)
	local function docisnij()
		local a = l.AbsoluteSize
		if not l.Parent or a.X < 2 or a.Y < 2 then
			return
		end
		local n = 0
		while l.TextFits == false and l.TextSize > min and n < 40 do
			l.TextSize -= 1
			n += 1
		end
	end
	docisnij()
	task.delay(0.1, docisnij)
end

-- Karol 18.12 (zadanie: kuźnia, EQ, Index na telefonie): napis rysowany na nowo przy każdym odświeżeniu — stały rozmiar
-- (bez TextScaled) zmniejszany do min, gdy się nie mieści; bez zapamiętywania wartości (napis ginie przy przerysowaniu)
-- Karol 19.12 (zadanie: czytelne napisy na telefonie): Luckiest Guy → Fredoka w drobnej treści (tytuły zostają)
local function krojTresci(t: Instance, px: number, props: { [string]: any }?): Font?
	if px >= M.KROJ_PROG or (props and props.FontFace ~= nil) then
		return nil
	end
	return if czcionka(t) == Enum.Font.LuckiestGuy then M.FREDOKA else nil
end

function M.napisStaly(t: Instance?, px: number, min: number?, props: { [string]: any }?)
	if not t then
		return
	end
	local l = t :: any
	for k, v in pairs(props or {}) do
		l[k] = v
	end
	local kroj = krojTresci(t, px, props)
	if kroj then
		l.FontFace = kroj
	end
	px = math.floor(px * M.SKALA_NAPISOW + 0.5) -- Karol 19.12: o 15% wyżej, dopasowanie pilnuje pola
	l.TextScaled = false
	local c = t:FindFirstChildOfClass("UITextSizeConstraint")
	if c then
		c.MaxTextSize, c.MinTextSize = 100, 1
	end
	M._rozmiar(t, px, min or M.PX_MIN)
end

export type Uklad = {
	aktywny: boolean,
	ustaw: (self: Uklad, o: Instance?, props: { [string]: any }) -> (),
	napis: (self: Uklad, t: Instance?, px: number, min: number?, props: { [string]: any }?) -> (),
	dopasuj: (self: Uklad, t: Instance?) -> (),
	przywroc: (self: Uklad) -> (),
}

function M.nowy(): any
	local T: any = { aktywny = false, _zapis = {}, _napisy = {}, _podpiete = {} }

	function T:ustaw(o: Instance?, props: { [string]: any })
		if not o then
			return
		end
		local z = self._zapis[o]
		if not z then
			z = {}
			self._zapis[o] = z
		end
		for k, v in pairs(props) do
			if z[k] == nil then
				z[k] = (o :: any)[k]
			end
			(o :: any)[k] = v
		end
	end

	-- największy rozmiar od px w dół do min, przy którym tekst mieści się w polu napisu
	function T:dopasuj(t: Instance?)
		local c = t and self._napisy[t]
		if not (c and t and self.aktywny) then
			return
		end
		M._rozmiar(t, c.px, c.min)
	end

	function T:napis(t: Instance?, px: number, min: number?, props: { [string]: any }?)
		if not t then
			return
		end
		local kroj = krojTresci(t, px, props) -- Karol 19.12: drobna treść krojem Fredoka
		px = math.floor(px * M.SKALA_NAPISOW + 0.5) -- Karol 19.12: o 15% wyżej, dopasowanie pilnuje pola
		local p: { [string]: any } = { TextScaled = false, TextSize = px }
		if kroj then
			p.FontFace = kroj
		end
		for k, v in pairs(props or {}) do
			p[k] = v
		end
		self:ustaw(t, p)
		local c = t:FindFirstChildOfClass("UITextSizeConstraint")
		if c then
			self:ustaw(c, { MaxTextSize = 100, MinTextSize = 1 })
		end
		self._napisy[t] = { px = px, min = min or M.PX_MIN }
		if not self._podpiete[t] then
			self._podpiete[t] = true
			t:GetPropertyChangedSignal("Text"):Connect(function()
				self:dopasuj(t)
			end)
		end
		self.aktywny = true
		self:dopasuj(t)
	end

	function T:przywroc()
		self.aktywny = false
		table.clear(self._napisy)
		for o, z in pairs(self._zapis) do
			for k, v in pairs(z) do
				(o :: any)[k] = v
			end
		end
		table.clear(self._zapis)
	end

	return T
end

return M
