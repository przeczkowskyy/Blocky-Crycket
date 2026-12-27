# -*- coding: utf-8 -*-
"""Kocia armia: wdrożenie do miejsca gry w Studio.

    python -B swiat/armia/narzedzia/wdroz.py siatki   # wzory modeli i palety (raz, po wgraniu modeli)
    python -B swiat/armia/narzedzia/wdroz.py dodatki  # dokładane siatki (imp_* w Workspace), bez ruszania reszty
    python -B swiat/armia/narzedzia/wdroz.py kod      # skrypty; wysyła tylko zmienione
    python -B swiat/armia/narzedzia/wdroz.py miejsce  # kuchnia, światło, postać, ustawienia
    python -B swiat/armia/narzedzia/wdroz.py wszystko

Pisze wyłącznie do miejsca o numerze MIEJSCE. Gdy w Studio otwarte jest coś innego, kończy pracę.
"""
import hashlib, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
K = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(K)
GRA = os.path.join(A, 'gra')
sys.path.insert(0, os.path.join(A, '..', '..', 'tools'))
from studio_mcp import StudioMCP
MIEJSCE = 96470881820072
Z = json.load(open(os.path.join(K, 'zasoby.json'), encoding='utf-8'))


def znajdz(s):
    t = s.call('list_roblox_studios', {})['text']
    for x in json.loads(t)['studios']:
        if int(x.get('placeId') or 0) == MIEJSCE: return x['id']
    sys.exit('Nie ma otwartego miejsca gry %d. Otwarte: %s' % (MIEJSCE, t[:300]))


def luau(s, sid, kod, limit=280):
    straz = 'assert(game.PlaceId == %d, "złe miejsce")\n' % MIEJSCE
    r = s.call('execute_luau', {'studio_id': sid, 'code': straz + kod, 'datamodel_type': 'Edit', 'timeout': limit})
    if r.get('is_error'): sys.exit('BŁĄD Studio: ' + r['text'][:1500])
    return r['text']


SIATKI = r'''
local Z = game:GetService("HttpService"):JSONDecode([==[%s]==])
local RS = game:GetService("ReplicatedStorage")
local zrodla = {}
for _, x in workspace:GetChildren() do if string.sub(x.Name, 1, 4) == "imp_" then table.insert(zrodla, x) end end
if #zrodla == 0 then return "brak imp_* w Workspace" end
local stare = RS:FindFirstChild("ArmiaModele")
if stare then stare:Destroy() end
local A = Instance.new("Folder"); A.Name = "ArmiaModele"
local S = Instance.new("Folder"); S.Name = "Siatki"; S.Parent = A
local P = Instance.new("Folder"); P.Name = "Palety"; P.Parent = A
local function url(n) return "rbxassetid://" .. string.format("%%d", Z[n]) end
local function paleta(kolor, metal, swiatlo)
	local a = Instance.new("SurfaceAppearance")
	a.ColorMap, a.RoughnessMap, a.MetalnessMap = url(kolor), url("paleta_szorstki"), url(metal)
	a.AlphaMode = Enum.AlphaMode.Overlay
	if swiatlo then
		pcall(function() a.EmissiveMaskContent = Content.fromUri(url("paleta_swiatlo")); a.EmissiveStrength = 1.6 end)
	end
	return a
end
local zwykla = paleta("paleta_kolor", "paleta_metal", true)
local zloto = paleta("paleta_zloto", "paleta_metal_zloty", false); zloto.Name = "zloto"; zloto.Parent = P
local tecza = paleta("paleta_tecza", "paleta_metal", true); tecza.Name = "tecza"; tecza.Parent = P
local n, szklo, dwa = 0, 0, 0
for _, m in zrodla do
	for _, x in m:GetDescendants() do
		if x:IsA("MeshPart") then
			if S:FindFirstChild(x.Name) then dwa += 1 else
				local c = x:Clone()
				c:ClearAllChildren()
				c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow, c.Massless = true, false, false, false, false, true
				c.CollisionFidelity = Enum.CollisionFidelity.Box
				c.CFrame, c.PivotOffset = CFrame.identity, CFrame.identity
				c.Color = Color3.new(1, 1, 1)
				if string.find(x.Name, "_szklo") then
					c.Material, c.Transparency, c.Color, c.Reflectance = Enum.Material.Glass, 0.62, Color3.fromRGB(190, 232, 255), 0.12
					szklo += 1
				else
					c.Material = Enum.Material.SmoothPlastic
					zwykla:Clone().Parent = c
				end
				c.Parent = S
				n += 1
			end
		end
	end
end
A.Parent = RS
for _, m in zrodla do m:Destroy() end
return string.format("wzory %%d, szkło %%d, powtórzone %%d", n, szklo, dwa)
'''


def siatki(s, sid):
    print('siatki:', luau(s, sid, SIATKI % json.dumps(Z)))


DODATKI = r'''
local S = game:GetService("ReplicatedStorage").ArmiaModele.Siatki
local n = 0
for _, m in workspace:GetChildren() do
	if string.sub(m.Name, 1, 4) == "imp_" then
		for _, x in m:GetDescendants() do
			if x:IsA("MeshPart") then
				local stara = S:FindFirstChild(x.Name)
				if stara then stara:Destroy() end
				local wzor = S:FindFirstChildWhichIsA("MeshPart")
				local c = x:Clone()
				c:ClearAllChildren()
				c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow, c.Massless = true, false, false, false, false, true
				c.CollisionFidelity = Enum.CollisionFidelity.Box
				c.CFrame, c.PivotOffset, c.Color, c.Material = CFrame.identity, CFrame.identity, Color3.new(1, 1, 1), Enum.Material.SmoothPlastic
				-- krążek ma zwykły kolor, szkło jest przezroczyste, reszta bierze paletę
				if string.find(x.Name, "_szklo") then
					c.Material, c.Transparency, c.Color, c.Reflectance = Enum.Material.Glass, 0.62, Color3.fromRGB(190, 232, 255), 0.12
				elseif string.sub(x.Name, 1, 4) ~= "krag" then wzor:FindFirstChildOfClass("SurfaceAppearance"):Clone().Parent = c end
				c.Parent = S
				n += 1
			end
		end
		m:Destroy()
	end
end
return "dołożone wzory: " .. n .. ", razem " .. #S:GetChildren()
'''


def dodatki(s, sid):
    """Siatki z narzedzia/dodatki.py: wstawić model jako imp_* do Workspace i uruchomić ten krok."""
    print('dodatki:', luau(s, sid, DODATKI))


def zrodla():
    """(ścieżka w Studio, klasa, treść) każdego skryptu gry."""
    w = []
    def dodaj(kat, miejsce):
        for n in sorted(os.listdir(os.path.join(GRA, kat))):
            p = os.path.join(GRA, kat, n)
            if os.path.isdir(p): dodaj(kat + '/' + n, miejsce + '/' + n); continue
            if not n.endswith('.luau'): continue
            t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
            if n == 'Zasoby.luau':
                assert 'local nr = {}' in t
                t = t.replace('local nr = {}', 'local nr = { %s }' % ', '.join('%s = "%d"' % (k, v) for k, v in sorted(Z.items()) if k[:3] in ('cz_', 'iko', 'ui_')))
            if n.endswith('.server.luau'): w.append((miejsce + '/' + n[:-12], 'Script', t))
            elif n.endswith('.client.luau'): w.append((miejsce + '/' + n[:-12], 'LocalScript', t))
            else: w.append((miejsce + '/' + n[:-5], 'ModuleScript', t))
    dodaj('wspolne', 'ReplicatedStorage/Armia')
    dodaj('serwer', 'ServerScriptService/Armia')
    dodaj('klient', 'StarterPlayer/StarterPlayerScripts/Armia')
    dodaj('pierwsze', 'ReplicatedFirst/Armia')
    return w


MAMY = r'''
local w = {}
for _, k in { game.ReplicatedStorage:FindFirstChild("Armia"), game.ServerScriptService:FindFirstChild("Armia"), game.StarterPlayer.StarterPlayerScripts:FindFirstChild("Armia"), game.ReplicatedFirst:FindFirstChild("Armia") } do
	for _, x in k:GetDescendants() do
		if x:IsA("LuaSourceContainer") then
			local p, y = x.Name, x.Parent
			while y and y ~= game do p = y.Name .. "/" .. p; y = y.Parent end
			w[p] = (x:GetAttribute("Skrot") or "?") .. " " .. #(x :: any).Source
		end
	end
end
return game:GetService("HttpService"):JSONEncode(w)
'''
WPISZ = r'''
local function daj(sciezka, klasa, skrot, tresc)
	local x = game
	local cz = string.split(sciezka, "/")
	for i = 1, #cz - 1 do
		local y = if x == game then game:GetService(cz[i]) elseif cz[i] == "StarterPlayerScripts" then x:FindFirstChildOfClass("StarterPlayerScripts") else x:FindFirstChild(cz[i])
		if not y then y = Instance.new("Folder"); y.Name = cz[i]; y.Parent = x end
		x = y
	end
	local s = x:FindFirstChild(cz[#cz])
	if s and s.ClassName ~= klasa then s:Destroy(); s = nil end
	if not s then s = Instance.new(klasa); s.Name = cz[#cz]; s.Parent = x end
	s.Source = tresc
	s:SetAttribute("Skrot", skrot)
end
'''


def kod(s, sid):
    mamy = json.loads(luau(s, sid, MAMY) or '{}')
    if isinstance(mamy, list): mamy = {}
    w = zrodla()
    paczka, ile, n = '', 0, 0
    def wyslij():
        nonlocal paczka, ile
        if paczka: luau(s, sid, WPISZ + paczka + '\nreturn "ok"')
        paczka, ile = '', 0
    for p, kl, t in w:
        h = hashlib.md5(t.encode('utf-8')).hexdigest()[:10]
        if mamy.get(p) == '%s %d' % (h, len(t.encode('utf-8'))): continue
        assert ']====]' not in t, p
        paczka += 'daj("%s", "%s", "%s", [====[\n%s]====])\n' % (p, kl, h, t)
        ile += len(t); n += 1
        if ile > 90000: wyslij()
    wyslij()
    zbedne = [p for p in mamy if p not in {x[0] for x in w}]
    if zbedne:
        luau(s, sid, 'for _, p in { %s } do local x = game; for i, c in string.split(p, "/") do x = if i == 1 then game:GetService(c) else x:FindFirstChild(c) end; if x then x:Destroy() end end' % ', '.join('"%s"' % p for p in zbedne))
    po = json.loads(luau(s, sid, MAMY))
    zle = [p for p, kl, t in w if po.get(p) != '%s %d' % (hashlib.md5(t.encode('utf-8')).hexdigest()[:10], len(t.encode('utf-8')))]
    print('kod: skryptów %d, wysłanych %d, usuniętych %s, niezgodnych %s' % (len(w), n, zbedne, zle))


def miejsce(s, sid):
    t = open(os.path.join(K, 'miejsce.luau'), encoding='utf-8').read()
    t = t.replace('--[[ZASOBY]]', 'local Z = game:GetService("HttpService"):JSONDecode([==[%s]==])' % json.dumps(Z))
    print('miejsce:', luau(s, sid, t))


if __name__ == '__main__':
    co = sys.argv[1:] or ['kod']
    if 'wszystko' in co: co = ['siatki', 'kod', 'miejsce']
    with StudioMCP(timeout=300) as s:
        sid = znajdz(s)
        for c in co: {'siatki': siatki, 'dodatki': dodatki, 'kod': kod, 'miejsce': miejsce}[c](s, sid)
