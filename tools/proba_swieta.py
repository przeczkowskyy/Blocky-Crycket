#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba świątecznego wydarzenia w Play (D-335, 24.12.2026): śnieg, choinka, czapki, wyłączenie po dacie. Ok. 1,5 min.

    python -B tools/proba_swieta.py <folder wyników POZA repo> [--studio <id>]

Play przez tools/studio_mcp.py (znacznik próby: świeży gracz w pamięci, bez prawdziwego zapisu).
  S01 daty: przed, w trakcie i po wydarzeniu; ile śniegu w mieście, krainie, walce i wyborze klasy
  S02 miasto: śnieg pada, choinka stoi, światełka migają grupami
  S03 czapki: karczmarz, mistrz gier, opiekunka i kowal mają czapkę na głowie, mag zostaje w kapeluszu
  S04 pod dachem nie pada, daleko od miasta choinka jest schowana, a śnieg pada dalej
  S05 śnieg naprawdę widać (zrzut z tej samej kamery ze śniegiem i bez) i nie zjada klatek na sekundę
  S06 koniec wydarzenia: śnieg, choinka i czapki znikają, dawne nakrycia głowy wracają
  S07 konsola bez błędów wydarzenia
"""
import io
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), TU):
    if _s not in sys.path:
        sys.path.insert(0, _s)
from proba_questow import KOD as KOD_Q  # noqa: E402

H = 'local H = game:GetService("HttpService") '
F = 'local f = workspace:FindFirstChild("Swieta") '
GLOWY = ('local G = {} for _, n in { "NpcLokalni", "KowalProba" } do local k = workspace:FindFirstChild(n) if k then '
         'for _, d in k:GetDescendants() do if d.Name == "Head" and d:IsA("BasePart") and d.Transparency >= 1 and d:FindFirstChild("Nos") '
         'then table.insert(G, d) end end end end ')
KOD = {
    "daty": H + ('local S = require(game:GetService("ReplicatedStorage").Shared.Swieta) return H:JSONEncode({ '
                 'S.czynne(S.POCZATEK - 1), S.czynne(S.POCZATEK), S.czynne(S.KONIEC - 1), S.czynne(S.KONIEC), S.czynne(), '
                 'S.ileSniegu(Vector3.new(990, 5, -697)), S.ileSniegu(Vector3.new(2500, 5, -700)), '
                 'S.ileSniegu(Vector3.new(-3000, 5, 3000)), S.ileSniegu(Vector3.new(0, 402, 4000)) })'),
    "stan": H + F + ('if not f then return H:JSONEncode({ brak = true }) end local c = f:FindFirstChild("Choinka") local g = {} '
                     'if c then for _, p in c:GetChildren() do if p.Name == "Swiatelko" and p.Transparency > 0.5 then g[tostring(p:GetAttribute("Grupa"))] = true end end end '
                     'local gr = {} for k in g do table.insert(gr, k) end '
                     'return H:JSONEncode({ snieg = f:GetAttribute("Snieg"), dach = f:GetAttribute("PodDachem"), czapki = f:GetAttribute("Czapki"), '
                     'czesci = f:GetAttribute("Czesci"), choinka = c ~= nil, zgaszone = gr })'),
    "czapki": H + GLOWY + ('local t = {} for _, g in G do local c = g:FindFirstChild("CzapkaMikolaja") local sp = c and c:FindFirstChildOfClass("Weld") '
                           'local stare = 0 for _, p in g:GetChildren() do if p:IsA("BasePart") and p.Transparency < 1 and (p.Name:match("^Beret") or p.Name:match("^Kapelusz") or p.Name:match("^Gogle")) then stare += 1 end end '
                           'local r = sp and g.CFrame:PointToObjectSpace((c.CFrame * sp.C1).Position) local v = g.CFrame.LookVector '
                           'table.insert(t, { kto = g.Parent.Name, mag = g:FindFirstChild("Kapelusz stozek") ~= nil, czapka = c ~= nil, stare = stare, '
                           'nad = r and r.Y - g.Size.Y / 2, bok = r and math.max(math.abs(r.X), math.abs(r.Z)), p = { g.Position.X, g.Position.Y, g.Position.Z }, v = { v.X, v.Z } }) end '
                           'return H:JSONEncode(t)'),
    "przenies": ('local c = game:GetService("Players"):GetPlayers()[1].Character c:PivotTo(CFrame.new(%s) * CFrame.Angles(0, %s, 0)) return "ok"'),
    "klatki": ('local R = game:GetService("RunService") local n, t = 0, os.clock() while os.clock() - t < 2.5 do R.RenderStepped:Wait() n += 1 end '
               'return string.format("%.1f", n / (os.clock() - t))'),
    "emitery": F + 'for _, e in f.ChmuraSniegu:GetChildren() do e.Enabled = %s end return "ok"',
    "koniec": F + 'f:SetAttribute("Koniec", true) return "ok"',
}


def jasniejsze(a, b):
    """Ułamek pikseli, które na zrzucie a są wyraźnie jaśniejsze niż na b (płatki na tle placu i domów)."""
    from PIL import ImageChops
    if a is None or b is None:
        return 0.0
    h = ImageChops.subtract(a.convert("L"), b.convert("L")).histogram()
    return sum(h[30:]) / float(sum(h))


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    wyj = os.path.abspath(argv[0])
    if os.path.normcase(wyj).startswith(os.path.normcase(REPO)):
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    lista = []

    def punkt(kod, ok, opis):
        lista.append(ok)
        print(time.strftime("%H:%M:%S"), kod, "OK" if ok else "BŁĄD", "—", opis, flush=True)

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            return s.call(n, dict(a or {}, studio_id=sid), timeout=timeout)

        def luau(kod, dm="Client"):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            return (r["text"] or "").strip()

        def js(kod, dm="Client"):
            v = json.loads(luau(kod, dm))
            return json.loads(v) if isinstance(v, str) else v

        def zrzut(nazwa, skad=None, na=None):
            a = {"capture_id": nazwa, "datamodel_type": "Client"}
            if skad:
                a.update(camera_position=skad, look_at_position=na)
            r = call("screen_capture", a, timeout=90)
            if r["is_error"] or not r.get("images"):
                print("bez zrzutu %s: %s" % (nazwa, r["text"][:120]))
                return
            from PIL import Image
            im = Image.open(io.BytesIO(r["images"][0])).convert("RGB")
            im.save(os.path.join(wyj, nazwa + ".jpg"), quality=88)
            return im

        def przenies(x, y, z, kat="0"):
            luau(KOD["przenies"] % ("%s, %s, %s" % (x, y, z), kat), "Server")
            time.sleep(2.5)

        if "Current Studio Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        print("Play:", call("start_stop_play", {"is_start": True})["text"][:80], flush=True)
        try:
            t0 = time.time()
            while time.time() - t0 < 60:
                try:
                    if luau('return tostring(game:GetService("Players").LocalPlayer.Character ~= nil)').strip('"') == "true":
                        break
                except StudioError:
                    pass
                time.sleep(1)
            for _ in range(12):
                w = js(KOD_Q["wybor_stan"])
                if w.get("klasa") and w.get("rasa") and not w.get("ekran") and w.get("kamera") == "Custom":
                    break
                call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.6)
            w = js(KOD_Q["wybor_stan"])
            if not (w.get("klasa") and w.get("rasa")) or w.get("ekran"):
                print("klasa (zdalnie):", luau(KOD_Q["wybor"]), flush=True)
            luau(KOD_Q["ukryj"])

            d = js(KOD["daty"])
            punkt("S01", d == [False, True, True, False, True, 1, 1, 0.35, 0], "daty i miejsca: %s" % d)

            przenies(985, 4, -704, "math.rad(-60)")
            time.sleep(5)
            a = js(KOD["stan"])
            grupy = set()
            for _ in range(8):
                grupy |= set(js(KOD["stan"]).get("zgaszone") or [])
                time.sleep(0.25)
            punkt("S02", (a.get("snieg") or 0) > 20 and a.get("choinka") and len(grupy) >= 2, "miasto: %s, gasną grupy %s" % (a, sorted(grupy)))
            KAM = ([986, 8, -713], [1009, 7.5, -684])
            zrzut("s02_plac", *KAM)
            zrzut("s02_choinka", [999, 6, -701], [1010, 8, -684])
            zrzut("s02_gracz")

            c = js(KOD["czapki"])
            zle = [q for q in c if q["mag"] == q["czapka"] or (q["czapka"] and (q["stare"] or not -0.1 < q["nad"] < 0.3 or q["bok"] > 0.2))]
            punkt("S03", sum(q["czapka"] for q in c) >= 3 and not zle,
                  "głowy: %s%s" % (", ".join("%s %s" % (q["kto"], "czapka" if q["czapka"] else ("kapelusz maga" if q["mag"] else "BEZ")) for q in c), "; źle: %s" % zle if zle else ""))
            for q in c:
                if q["czapka"]:
                    x, y, z = q["p"]
                    zrzut("s03_" + "".join(k if k.isalnum() else "_" for k in q["kto"]), [x + q["v"][0] * 7 + 1.5, y + 1.2, z + q["v"][1] * 7], [x, y + 0.2, z])

            k1 = float(luau(KOD["klatki"]).strip('"'))
            ze = zrzut("s05_ze_sniegiem", *KAM)
            luau(KOD["emitery"] % "false")
            time.sleep(7)
            k0 = float(luau(KOD["klatki"]).strip('"'))
            bez, bez2 = zrzut("s05_bez", *KAM), zrzut("s05_bez2", *KAM)
            widac = jasniejsze(ze, bez) - jasniejsze(bez2, bez)
            luau(KOD["emitery"] % "true")
            punkt("S05", widac > 0.0008 and k1 > k0 * 0.85, "płatki na %.2f%% kadru; klatki na sekundę: ze śniegiem %.1f, bez %.1f" % (100 * widac, k1, k0))

            przenies(957, 4, -733)
            b = js(KOD["stan"])
            przenies(2150, 6, -700, "math.rad(-90)")
            time.sleep(5)
            e = js(KOD["stan"])
            zrzut("s04_dzungla")
            punkt("S04", b.get("dach") and b.get("snieg") == 0 and not e.get("choinka") and (e.get("snieg") or 0) > 20,
                  "karczma: %s; Dżungla: %s" % (b, e))

            przenies(985, 4, -704)
            luau(KOD["koniec"])
            time.sleep(1.5)
            c = js(KOD["czapki"])
            punkt("S06", js(KOD["stan"]).get("brak") is True and not any(q["czapka"] for q in c) and any(q["stare"] for q in c),
                  "po wydarzeniu: folder %s, czapek %d, dawne nakrycia wróciły: %s" % (js(KOD["stan"]), sum(q["czapka"] for q in c), [q["stare"] for q in c]))
            kons = call("get_console_output")["text"]
            zle = [x[:200] for x in kons.splitlines() if "wieta" in x and ("rror" in x or "attempt" in x or "Stack" in x or ":" in x)]
            punkt("S07", not zle, "konsola: %s" % (zle[:3] or "bez błędów wydarzenia"))
        finally:
            print("Stop:", call("start_stop_play", {"is_start": False})["text"][:80], flush=True)
    print("WYNIK %d/%d" % (sum(map(bool, lista)), len(lista)))
    sys.exit(0 if lista and all(lista) else 1)


if __name__ == "__main__":
    main()
