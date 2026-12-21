#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modele z gry do osobnego miejsca (np. lokalnego pliku zapowiedzi) — SerializationService przez Studio MCP.

Karol 21.12.2026 (zadanie: zapowiedź w Roblox 1:1 z grą). Zrzut idzie z miejsca gry TYLKO DO ODCZYTU: instancje
są serializowane w pamięci, nic w miejscu gry się nie zmienia. Wczytanie odmawia, gdy docelowe Studio ma otwarte
miejsce gry (PlaceId 129485428021967) — modele trafiają tylko do innego miejsca, do folderu `Workspace/ModeleZGry`
(punkt historii: Ctrl+Z cofa całość).

Uwaga o siatkach: MeshPart, Decal, Texture i obrazy przenoszą się z numerami zasobów gry i wyświetlają się w innym
miejscu, gdy konto zalogowane w Studio ma do nich prawo. Sprawdzone 21.12.2026 (zapowiedź „In this town”): na koncie
Karola bronie, zbroje kota i jajko leśne wyświetliły się w lokalnym pliku z siatkami i teksturami. Odmawia tylko
`game:GetObjects` całych modeli-zasobów z gry („Requester does not have permission”), dlatego narzędzie kopiuje
instancje z otwartego miejsca gry zamiast wstawiać zasoby. Na innym koncie siatki mogą zostać puste — zrzut wylicza
numery zasobów (plik .json obok .b64). Bryły (Part, WedgePart, SpecialMesh z kształtem wbudowanym) przenoszą się 1:1.

Użycie (z głównego folderu repo):
    python -B tools/marketing/modele_z_gry.py szukaj --studio <id gry> lisciolis [--pod Workspace/PetyProba]
    python -B tools/marketing/modele_z_gry.py lista  --studio <id gry> Workspace/TestWalki2
    python -B tools/marketing/modele_z_gry.py zrzut  --studio <id gry> Workspace/TestWalki2/Aktorzy/lesny_slime ...
    python -B tools/marketing/modele_z_gry.py zrzut  --studio <id gry> --zestaw zapowiedz
    python -B tools/marketing/modele_z_gry.py sprawdz --studio <id dowolnego> plik.b64 ...   # bez wstawiania
    python -B tools/marketing/modele_z_gry.py wczytaj --studio <id lokalnego> plik.b64 ...

Pliki domyślnie w %LOCALAPPDATA%\\BlockyCrycket\\marketing\\modele (zmiana: --folder).
"""
import argparse
import json
import os
import re
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(TU))
from studio_mcp import StudioMCP  # noqa: E402

PLACE_GRY = 129485428021967
KAWALEK = 40_000  # znaków base64 na jedno wywołanie (odpowiedź MCP ucina dłuższe teksty, 21.12: ok. 80 tys.)

# Zestaw do zapowiedzi (Las). Ścieżki sprawdzone w repo 21.12.2026; brakujące zrzut pomija z komunikatem.
ZESTAWY = {
    "zapowiedz": [
        "Workspace/TestWalki2/Aktorzy/lesny_slime",
        "Workspace/TestWalki2/Aktorzy/muchomornik",
        "Workspace/TestWalki2/Aktorzy/cierniowy_wilk",
        "Workspace/TestWalki2/Aktorzy/lesny_troll",
        "Workspace/TestWalki2/Aktorzy/straznik_lasu",
        "ReplicatedStorage/BronieKlas/kot_rycerz_kamien_na_kijku",
        "ReplicatedStorage/BronieKlas/kot_rycerz_podworkowy_miecz",
        "ReplicatedStorage/BronieKlas/kot_rycerz_targowy_miecz",
        "ReplicatedStorage/BronieKlas/kot_rycerz_giermek_miecz",
        "ReplicatedStorage/KluczeBram/klucz_las",
        "Workspace/JajkoKorowePodglad",
    ],
}

LUAU_B64 = r"""
local ALF = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
local function b64(buf: buffer): string
	local n = buffer.len(buf)
	local out = buffer.create(4 * math.ceil(n / 3))
	local kody = {}
	for i = 1, 64 do kody[i - 1] = string.byte(ALF, i) end
	local i, o = 0, 0
	while i < n do
		local a = buffer.readu8(buf, i)
		local b = if i + 1 < n then buffer.readu8(buf, i + 1) else 0
		local c = if i + 2 < n then buffer.readu8(buf, i + 2) else 0
		local v = a * 65536 + b * 256 + c
		buffer.writeu8(out, o, kody[bit32.rshift(v, 18)])
		buffer.writeu8(out, o + 1, kody[bit32.band(bit32.rshift(v, 12), 63)])
		buffer.writeu8(out, o + 2, if i + 1 < n then kody[bit32.band(bit32.rshift(v, 6), 63)] else 61)
		buffer.writeu8(out, o + 3, if i + 2 < n then kody[bit32.band(v, 63)] else 61)
		i += 3; o += 4
	end
	return buffer.tostring(out)
end
local function zb64(s: string): buffer
	local wart = {}
	for i = 1, 64 do wart[string.byte(ALF, i)] = i - 1 end
	local n = #s
	local pad = 0
	if string.sub(s, -1) == "=" then pad += 1 end
	if string.sub(s, -2, -2) == "=" then pad += 1 end
	local out = buffer.create(n // 4 * 3 - pad)
	local o, dl = 0, buffer.len(out)
	for i = 1, n, 4 do
		local a, b, c, d = string.byte(s, i, i + 3)
		local v = wart[a] * 262144 + wart[b] * 4096 + (wart[c] or 0) * 64 + (wart[d] or 0)
		if o < dl then buffer.writeu8(out, o, bit32.rshift(v, 16)) end
		if o + 1 < dl then buffer.writeu8(out, o + 1, bit32.band(bit32.rshift(v, 8), 255)) end
		if o + 2 < dl then buffer.writeu8(out, o + 2, bit32.band(v, 255)) end
		o += 3
	end
	return out
end
local function znajdz(sciezka: string): Instance?
	local cz = string.split(sciezka, "/")
	local ok, x = pcall(function() return game:GetService(cz[1]) end)
	if not ok or not x then x = game:FindFirstChild(cz[1]) end
	for i = 2, #cz do
		if not x then return nil end
		x = x:FindFirstChild(cz[i])
	end
	return x
end
"""


def _studio_ok(s, studio):
    r = s.call("execute_luau", {"studio_id": studio, "datamodel_type": "Edit", "code": "return game.PlaceId"}, 60)
    if r["is_error"]:
        raise SystemExit("Studio nie odpowiada: " + r["text"][:300])
    return int(re.findall(r"-?\d+", r["text"])[0])


def _luau(s, studio, kod, timeout=300):
    r = s.call("execute_luau", {"studio_id": studio, "datamodel_type": "Edit", "code": kod, "timeout": timeout},
               timeout + 30)
    if r["is_error"]:
        raise RuntimeError(r["text"][:800])
    return r["text"]


def _json(tekst):
    m = re.search(r"\{.*\}", tekst, re.S)
    return json.loads(m.group(0)) if m else {}


def _nazwa_pliku(sciezka):
    return re.sub(r"[^A-Za-z0-9_\-]+", "_", sciezka.split("/")[-1]) or "model"


def zrzut(s, studio, sciezki, folder):
    place = _studio_ok(s, studio)
    if place != PLACE_GRY:
        print(f"Uwaga: Studio ma PlaceId {place}, nie miejsce gry — zrzut i tak tylko czyta.")
    os.makedirs(folder, exist_ok=True)
    for sc in sciezki:
        kod = LUAU_B64 + f"""
local HttpService = game:GetService("HttpService")
local x = znajdz({json.dumps(sc)})
if not x then return HttpService:JSONEncode({{ brak = true }}) end
local buf = game:GetService("SerializationService"):SerializeInstancesAsync({{ x }})
local s = b64(buf)
_G.__bc_zrzut = s
local licz, zasoby = {{}}, {{}}
local function zasob(v)
	if typeof(v) == "string" and string.find(v, "%d%d%d%d%d") then zasoby[v] = true end
end
local wszystkie = x:GetDescendants()
table.insert(wszystkie, x)
for _, d in ipairs(wszystkie) do
	licz[d.ClassName] = (licz[d.ClassName] or 0) + 1
	if d:IsA("MeshPart") then zasob(d.MeshId); zasob(d.TextureID)
	elseif d:IsA("SpecialMesh") or d:IsA("FileMesh") then zasob(d.MeshId); zasob(d.TextureId)
	elseif d:IsA("Decal") or d:IsA("Texture") then zasob(d.Texture)
	elseif d:IsA("SurfaceAppearance") then zasob(d.ColorMap)
	elseif d:IsA("ImageLabel") or d:IsA("ImageButton") then zasob(d.Image)
	elseif d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") then zasob(d.Texture)
	elseif d:IsA("Sound") then zasob(d.SoundId) end
end
local lz = {{}}
for k in pairs(zasoby) do table.insert(lz, k) end
table.sort(lz)
return HttpService:JSONEncode({{ dlugosc = #s, bajty = buffer.len(buf), klasy = licz, zasoby = lz,
	klasa = x.ClassName, pivot = if x:IsA("PVInstance") then tostring(x:GetPivot()) else nil }})
"""
        try:
            meta = _json(_luau(s, studio, kod))
        except RuntimeError as e:
            print(f"BŁĄD  {sc}: {e}")
            continue
        if meta.get("brak"):
            print(f"BRAK  {sc} — nie ma takiej instancji (użyj: szukaj / lista)")
            continue
        n, kaw = meta["dlugosc"], []
        for a in range(1, n + 1, KAWALEK):
            ma = min(KAWALEK, n - a + 1)
            for _proba in range(3):
                k = _luau(s, studio, f"return string.sub(_G.__bc_zrzut, {a}, {a + KAWALEK - 1})", 120).strip()
                if len(k) == ma:
                    break
            kaw.append(k)
        _luau(s, studio, "_G.__bc_zrzut = nil; return 'ok'", 60)
        tekst = "".join(kaw)
        if len(tekst) != n:
            print(f"BŁĄD  {sc}: odebrano {len(tekst)} z {n} znaków")
            continue
        nazwa = _nazwa_pliku(sc)
        with open(os.path.join(folder, nazwa + ".b64"), "w", encoding="ascii") as f:
            f.write(tekst)
        meta["sciezka"], meta["place"] = sc, place
        with open(os.path.join(folder, nazwa + ".json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
        siatki = sum(v for k, v in meta["klasy"].items() if k in ("MeshPart",))
        print(f"OK    {sc} → {nazwa}.b64 ({meta['bajty'] // 1024} KB, instancji {sum(meta['klasy'].values())}, "
              f"MeshPart {siatki}, zasobów z numerem {len(meta['zasoby'])})")


def _wyslij(s, studio, plik):
    with open(plik, encoding="ascii") as f:
        tekst = f.read().strip()
    if not re.fullmatch(r"[A-Za-z0-9+/=]+", tekst):
        raise SystemExit(f"{plik}: to nie jest base64")
    _luau(s, studio, "_G.__bc_wczyt = {}; return 'ok'", 60)
    for a in range(0, len(tekst), KAWALEK):
        _luau(s, studio, f'table.insert(_G.__bc_wczyt, "{tekst[a:a + KAWALEK]}"); return "ok"', 120)


def sprawdz(s, studio, pliki, wstaw):
    place = _studio_ok(s, studio)
    if wstaw and place == PLACE_GRY:
        raise SystemExit("Odmowa: to Studio ma otwarte miejsce gry. Wczytuję tylko do innego miejsca.")
    for plik in pliki:
        _wyslij(s, studio, plik)
        kod = LUAU_B64 + f"""
local HttpService = game:GetService("HttpService")
local s = table.concat(_G.__bc_wczyt)
_G.__bc_wczyt = nil
local lista = game:GetService("SerializationService"):DeserializeInstancesAsync(zb64(s))
local opis = {{}}
local wstaw = {"true" if wstaw else "false"}
local CH = game:GetService("ChangeHistoryService")
local zapis = if wstaw then CH:TryBeginRecording("ModeleZGry") else nil
local folder = nil
if wstaw then
	folder = workspace:FindFirstChild("ModeleZGry") or Instance.new("Folder")
	folder.Name = "ModeleZGry"
	folder.Parent = workspace
end
for _, x in ipairs(lista) do
	table.insert(opis, x.Name .. " (" .. x.ClassName .. ", potomków " .. #x:GetDescendants() .. ")")
	if wstaw then x.Parent = folder else x:Destroy() end
end
if zapis then CH:FinishRecording(zapis, Enum.FinishRecordingOperation.Commit) end
return HttpService:JSONEncode({{ opis = opis }})
"""
        wynik = _json(_luau(s, studio, kod))
        print(f"{'WSTAWIONE' if wstaw else 'OK (bez wstawiania)'}  {os.path.basename(plik)}: "
              + "; ".join(wynik.get("opis", [])))


def szukaj(s, studio, nazwa, pod):
    kod = LUAU_B64 + f"""
local wynik = {{}}
local korzenie = {json.dumps(pod)} ~= "" and {{ znajdz({json.dumps(pod)}) }} or {{ workspace, game:GetService("ReplicatedStorage"), game:GetService("ServerStorage") }}
for _, k in ipairs(korzenie) do
	if k then
		for _, d in ipairs(k:GetDescendants()) do
			if string.find(string.lower(d.Name), string.lower({json.dumps(nazwa)}), 1, true) and #wynik < 40 then
				table.insert(wynik, d:GetFullName() .. "  [" .. d.ClassName .. ", potomków " .. #d:GetDescendants() .. "]")
			end
		end
	end
end
return table.concat(wynik, "\\n")
"""
    print(_luau(s, studio, kod) or "(nic)")


def lista(s, studio, sciezka):
    kod = LUAU_B64 + f"""
local x = znajdz({json.dumps(sciezka)})
if not x then return "BRAK" end
local w = {{}}
for _, d in ipairs(x:GetChildren()) do table.insert(w, d.Name .. "  [" .. d.ClassName .. ", potomków " .. #d:GetDescendants() .. "]") end
table.sort(w)
return table.concat(w, "\\n")
"""
    print(_luau(s, studio, kod))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    domyslny = os.path.join(os.environ.get("LOCALAPPDATA", "."), "BlockyCrycket", "marketing", "modele")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("polecenie", choices=["zrzut", "sprawdz", "wczytaj", "szukaj", "lista"])
    p.add_argument("cele", nargs="*")
    p.add_argument("--studio", required=True)
    p.add_argument("--zestaw", choices=sorted(ZESTAWY))
    p.add_argument("--pod", default="")
    p.add_argument("--folder", default=domyslny)
    a = p.parse_args()
    with StudioMCP(timeout=600) as s:
        if a.polecenie == "zrzut":
            zrzut(s, a.studio, a.cele + (ZESTAWY[a.zestaw] if a.zestaw else []), a.folder)
        elif a.polecenie in ("sprawdz", "wczytaj"):
            pliki = [c if os.path.isfile(c) else os.path.join(a.folder, c) for c in a.cele]
            sprawdz(s, a.studio, pliki, a.polecenie == "wczytaj")
        elif a.polecenie == "szukaj":
            szukaj(s, a.studio, a.cele[0], a.pod)
        else:
            lista(s, a.studio, a.cele[0])


if __name__ == "__main__":
    main()
