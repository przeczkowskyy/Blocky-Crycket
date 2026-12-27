#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ciepłe barwy zbroi (napierśniki, rękawice, pasy, buty) pod światło gry: podmiana samej tekstury-palety, bez ruszania brył.

    python -B swiat/postacie/barwy_zbroi.py plan                     # palety z siatek lokalnych → wynik/barwy_zbroi/*.png
    python -B swiat/postacie/barwy_zbroi.py wgraj   --studio <id>    # nowe palety → obrazy Roblox (przez Studio)
    python -B swiat/postacie/barwy_zbroi.py podmien --studio <id>    # TextureID w ReplicatedStorage/ZbrojeKota (po „tak”)
    python -B swiat/postacie/barwy_zbroi.py cofnij  --studio <id>    # poprzednie TextureID

Zestawy: te, których nakrycia głowy dostały ciepłe barwy (helmy_swiatlo.HELMY). Stan: barwy_zbroi.json {stara tekstura:
{nowa, rzeczy}}. Po ponownym `wstaw` zbroi w zbroje_gladkie_roblox.py trzeba powtórzyć `podmien`.
"""
import functools
import http.server
import glob
import io
import json
import os
import re
import struct
import sys
import tempfile
import threading

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (REPO, os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
STAN = os.path.join(TU, "barwy_zbroi.json")
PNG = os.path.join(TU, "wynik", "barwy_zbroi")
PROG = 0.05                                                 # część powierzchni w barwach, które się zmieniają
CZYTAJ = '''local o = {} for _, m in game.ReplicatedStorage.ZbrojeKota:GetChildren() do for _, d in m:GetDescendants() do
if d:IsA("MeshPart") and d.TextureID ~= "" then o[m.Name] = string.match(d.TextureID, "%d+") end end end
return game:GetService("HttpService"):JSONEncode(o)'''
PODMIEN = '''local z = game:GetService("HttpService"):JSONDecode([==[%s]==]) local n, brak = 0, {}
local CH = game:GetService("ChangeHistoryService") CH:SetWaypoint("Barwy zbroi: przed")
for id, p in z do local m = game.ReplicatedStorage.ZbrojeKota:FindFirstChild(id) local t = 0
if m then for _, d in m:GetDescendants() do if d:IsA("MeshPart") and string.match(d.TextureID, "%%d+") == p[1] then
d.TextureID = "rbxassetid://" .. p[2] t += 1 end end end if t > 0 then n += 1 else table.insert(brak, id) end end
CH:SetWaypoint("Barwy zbroi") return n .. " podmienionych; bez zmian: " .. table.concat(brak, ", ")'''


def _glb(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def _acc(j, B, i):
    import numpy as np
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
    t = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]
    return np.frombuffer(B, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)


def _udzial(p):
    """(obraz palety, część powierzchni w barwach ciepłych)."""
    import numpy as np
    from PIL import Image
    from swiat.postacie.helmy_swiatlo import popraw
    j, B = _glb(p)
    v = j["bufferViews"][j["images"][0]["bufferView"]]
    o = v.get("byteOffset", 0)
    T = np.asarray(Image.open(io.BytesIO(B[o:o + v["byteLength"]])).convert("RGB"))
    h, razem, cieple = T.shape[0], 0.0, 0.0
    for me in j["meshes"]:
        for pr in me["primitives"]:
            if "TEXCOORD_0" not in pr["attributes"]:
                continue
            P, U = (_acc(j, B, pr["attributes"][k]) for k in ("POSITION", "TEXCOORD_0"))
            F = _acc(j, B, pr["indices"]).reshape(-1, 3)
            A = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)
            c = np.clip((U[F].mean(1) * h).astype(int), 0, h - 1)
            px = T[c[:, 1], c[:, 0]]
            razem += A.sum()
            for k in {tuple(x) for x in px}:
                a = "%02X%02X%02X" % tuple(int(x) for x in k)
                if popraw(a) != a:
                    cieple += A[(px == k).all(1)].sum()
    return T, float(cieple / max(razem, 1e-9))


def plan(luau):
    import numpy as np
    from PIL import Image
    from swiat.postacie import helmy_ikony as H, helmy_swiatlo as HS, przymiarka_v3 as P
    Z, w_grze = H._z_gry(), json.loads(luau(CZYTAJ))
    os.makedirs(PNG, exist_ok=True)
    grupy, obrazy = {}, {}
    for zid in sorted({H.HELMY[i][0] for i in HS.HELMY}):
        for q in Z.opis_zestawu(zid)["przedmioty"]:
            i = q["id"]
            if i in H.HELMY or i not in w_grze:
                continue
            p = os.path.join(P.GRA, i + ".glb")
            T, u = _udzial(p if os.path.isfile(p) else os.path.join(Z.WYNIK, i + ".glb"))
            t = w_grze[i]
            if t in obrazy and not np.array_equal(obrazy[t], T):
                sys.exit("STOP: %s ma inną paletę niż reszta z teksturą %s" % (i, t))
            obrazy[t] = T
            if u >= PROG:
                grupy.setdefault(t, []).append(i)
    st = json.load(open(STAN, encoding="utf-8")) if os.path.isfile(STAN) else {}
    for t, rzeczy in grupy.items():
        T = obrazy[t].copy()
        for k in {tuple(x) for x in T.reshape(-1, 3)}:
            n = HS.popraw("%02X%02X%02X" % tuple(int(x) for x in k))
            T[(obrazy[t] == k).all(2)] = [int(n[a:a + 2], 16) for a in (0, 2, 4)]
        Image.fromarray(T).save(os.path.join(PNG, t + ".png"))
        st.setdefault(t, {})["rzeczy"] = sorted(rzeczy)
    _zapisz(st)
    print("palet:", len(grupy), "| części zbroi:", sum(map(len, grupy.values())))


def _zapisz(st):
    with open(STAN, "w", encoding="utf-8", newline="\n") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)


def wgraj(call):
    st = json.load(open(STAN, encoding="utf-8"))
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=PNG)
    h.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    czeka = [t for t, d in st.items() if not d.get("nowa")]
    for n in range(0, len(czeka), 9):
        url = {"http://127.0.0.1:%d/%s.png" % (srv.server_address[1], t): t for t in czeka[n:n + 9]}
        r = call("upload_image", {"imagePaths": list(url)})["text"] or ""
        r = r.replace('\\"', '"').replace("\\/", "/")
        for u, t in url.items():
            m = re.search(re.escape(u) + r'"\s*:\s*"rbxassetid://(\d+)"', r)
            if m:
                st[t]["nowa"] = m.group(1)
        _zapisz(st)
        if not any(st[t].get("nowa") for t in url.values()):
            sys.exit("Studio nie wgrało paczki: " + r[:400])
    srv.shutdown()
    print("wgrane: %d/%d" % (sum(bool(d.get("nowa")) for d in st.values()), len(st)))


def main(argv):
    from studio_mcp import StudioMCP
    sid = argv[argv.index("--studio") + 1]
    with StudioMCP(timeout=300) as s:
        call = lambda n, a: s.call(n, dict(a, studio_id=sid), timeout=300)  # noqa: E731
        if "Current Studio Mode: Edit" not in call("get_studio_state", {})["text"]:
            sys.exit("Studio nie jest w trybie Edit")

        def luau(k):
            r = call("execute_luau", {"code": k, "datamodel_type": "Edit"})
            if r["is_error"]:
                sys.exit(r["text"][:600])
            w = r["text"].strip()
            return json.loads(w) if w.startswith('"') else w
        if argv[0] == "plan":
            plan(luau)
        elif argv[0] == "wgraj":
            wgraj(call)
        elif argv[0] in ("podmien", "cofnij"):
            st = json.load(open(STAN, encoding="utf-8"))
            pary = {i: [t, d["nowa"]][::1 if argv[0] == "podmien" else -1] for t, d in st.items() for i in d["rzeczy"]}
            print(luau(PODMIEN % json.dumps(pary)))
        else:
            sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
