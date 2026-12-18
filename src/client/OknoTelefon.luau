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
end

-- Karol 18.12 (zadanie: kuźnia, EQ, Index na telefonie): napis rysowany na nowo przy każdym odświeżeniu — stały rozmiar
-- (bez TextScaled) zmniejszany do min, gdy się nie mieści; bez zapamiętywania wartości (napis ginie przy przerysowaniu)
function M.napisStaly(t: Instance?, px: number, min: number?, props: { [string]: any }?)
	if not t then
		return
	end
	local l = t :: any
	for k, v in pairs(props or {}) do
		l[k] = v
	end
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
		local p: { [string]: any } = { TextScaled = false, TextSize = px }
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
