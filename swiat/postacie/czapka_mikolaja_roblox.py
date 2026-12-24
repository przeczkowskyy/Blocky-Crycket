#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Czapka Mikołaja (czapka_mikolaja.py) → Roblox: zasób Model z GLB i wzór ReplicatedStorage/SwietaCzapka (D-335).

    python -B swiat/postacie/czapka_mikolaja_roblox.py [--studio <id>]      # wgranie (raz) i wzór w Studio, tylko Edit

Droga wgrywania i stan jak przy kluczach bram (klucze_bram_roblox.py): stan zapisany przed wysłaniem, bez numeru konta,
zasób z numerem nie jest wysyłany drugi raz. Folder SwietaCzapka (atrybut Wygenerowane) ma jedną część „Czapka”
(MeshPart, mapa koloru jako TextureID) z zaczepem „Punkt” = środek wierzchu głowy, przód −Z. Atrybut SzerGlowy = głowa,
do której pasuje model; SwietaModele.czapka skaluje do innej.
"""
import argparse
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path[:0] = [REPO, os.path.join(REPO, "tools"), TU]
import klucze_bram_roblox as K  # noqa: E402

GLB = os.path.join(TU, "wynik", "czapka_mikolaja", "czapka_mikolaja.glb")
K.KONTENER = "SwietaCzapka"
K.STAN = os.path.join(TU, "czapka_mikolaja_zasoby.json")
K.ZRODLO = "swiat/postacie/czapka_mikolaja.py (D-335, Karol 24.12.2026): czapka Mikołaja mieszkańców na czas świąt"
OPIS = ("Zasób Model czapki Mikołaja (GLB z wynik/czapka_mikolaja) wgrany do Roblox przez Studio. "
        "Pisze swiat/postacie/czapka_mikolaja_roblox.py — nie edytować ręcznie.")
CZAPKA = {"id": "czapka_mikolaja", "nazwa": "Czapka Mikołaja", "rodzaj": "czapka", "kraina": "event", "glb": GLB}

USTAW = r'''
local P = game:GetService("HttpService"):JSONDecode(__JSON__)
local k = game:GetService("ReplicatedStorage"):FindFirstChild("__K__")
local imp = k and k:FindFirstChild(P.import)
local mp = imp and imp:FindFirstChildWhichIsA("MeshPart", true)
if not mp then return "STOP: import bez MeshPart" end
local stara = k:FindFirstChild("Czapka")
if stara then stara:Destroy() end
for _, d in mp:GetChildren() do
	if d:IsA("SurfaceAppearance") and d.ColorMap ~= "" then
		mp.TextureID = d.ColorMap -- mapa z importu na TextureID, jak przy kluczach i postaciach
	end
	d:Destroy()
end
mp.Name = "Czapka"
mp.Color = Color3.new(1, 1, 1)
mp.Material = Enum.Material.Fabric -- matowa tkanina, bez połysku plastiku
mp.Size = Vector3.new(P.size[1], P.size[2], P.size[3])
mp.CFrame = CFrame.new()
mp.Anchored, mp.Massless = true, true
mp.CanCollide, mp.CanTouch, mp.CanQuery, mp.CastShadow = false, false, false, true
mp:SetAttribute("SzerGlowy", 1.6)
mp:SetAttribute("ZasobModelu", P.zasob)
local att = Instance.new("Attachment")
att.Name = "Punkt"
att.CFrame = CFrame.new(P.pos[1], P.pos[2], P.pos[3]) * CFrame.fromOrientation(math.rad(P.rot[1]), math.rad(P.rot[2]), math.rad(P.rot[3]))
att.Parent = mp
mp.Parent = k
imp:Destroy()
return string.format("OK Czapka %.2f×%.2f×%.2f, tekstura %s, Punkt %s", mp.Size.X, mp.Size.Y, mp.Size.Z,
	if mp.TextureID ~= "" then "jest" else "BRAK", tostring(att.Position))
'''


def main():
    for st in (sys.stdout, sys.stderr):
        st.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio")
    a = ap.parse_args()
    import roblox_import as RI
    from studio_mcp import StudioError, StudioMCP, first_studio_id
    with StudioMCP(timeout=300) as s:
        sid = a.studio or first_studio_id(s)

        def luau(kod):
            r = s.call("execute_luau", {"code": K.NAGLOWEK + kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
            w = (r["text"] or "").strip().strip('"')
            if r["is_error"] or w.startswith("STOP"):
                sys.exit(w[:1500])
            return w

        def chmura(metoda, endpoint, body=None, files=None, scopes=("asset:read",)):
            arg = {"method": metoda, "endpoint": endpoint, "scopes": list(scopes), "studio_id": sid}
            if body is not None:
                arg["body"] = json.dumps(body).replace("swiat/postacie/klucze_bram", "swiat/postacie/czapka_mikolaja")
            if files:
                arg["files"] = files
            r = s.call("open_cloud_invoke", arg, timeout=300)
            kod_http, dane = RI.rozbierz_odpowiedz(r["text"] or "")
            return kod_http, dane, r["text"] or "", bool(r["is_error"])

        st = K.stan()
        K.wgraj([CZAPKA], st, luau, chmura, RI, StudioError)
        with open(K.STAN, encoding="utf-8") as f:
            zapis = json.load(f)
        with open(K.STAN, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(dict(zapis, opis=OPIS), ensure_ascii=False, indent=2) + "\n")
        z = st.get(CZAPKA["id"]) or {}
        if not z.get("asset"):
            return 1
        co = "czapka Mikołaja"
        print("kontener:", luau(K.kod(K.KONTENER_KOD, CO=co)))
        imp = "czapka_import"
        luau(K.kod(K.PRZED_WSTAWIENIEM, IMPORT=imp))
        r = s.call("insert_asset", {"assetId": str(z["asset"]), "assetName": imp, "assetType": "Model",
                                    "parentPath": "game.ReplicatedStorage." + K.KONTENER, "studio_id": sid}, timeout=300)
        if r["is_error"]:
            sys.exit("insert_asset: " + (r["text"] or "")[:400])
        w = json.loads(luau(K.kod(K.POMIAR, IMPORT=imp)))
        if w.get("blad") or "ciezkosc" not in w:
            sys.exit("pomiar siatki: %s" % (w.get("blad") or w.get("blad_mesh")))
        mn, mx, sr = K.glb_ciezkosc(GLB)
        rozm = [mx[i] - mn[i] for i in range(3)]
        bledy = K.ocen_obrot(sr, w["ciezkosc"], rozm, w["skrzynka"])
        obrot = min(bledy, key=bledy.get)
        znak = K.KANDYDACI[obrot]
        pos = [round(-(mn[i] + mx[i]) / 2 * znak[i], 4) + 0.0 for i in range(3)]
        rot = {"bez_obrotu": (0, 0, 0), "Y180": (0, 180, 0), "X180": (180, 0, 0), "Z180": (0, 0, 180)}[obrot]
        print("obrót importera: %s, błędy %s" % (obrot, {n: round(b, 3) for n, b in bledy.items()}))
        P = {"import": imp, "pos": pos, "rot": rot, "size": [round(v, 4) for v in rozm], "zasob": str(z["asset"])}
        print(luau(K.kod(USTAW, JSON=json.dumps(json.dumps(P, ensure_ascii=False), ensure_ascii=False))))
        print("gotowe:", luau(K.kod(K.KONIEC_KOD, CO=co)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
