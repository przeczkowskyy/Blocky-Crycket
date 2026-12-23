# -*- coding: utf-8 -*-
"""Przejście Gór pieszo w Roblox Studio (tryb Play): czy z punktu przybycia da się dojść przez wszystkie strefy do Kręgu
Pasterza bez zacinania, skakania i wypadania z mapy. Sama włącza i wyłącza Play, niczego nie zapisuje.

    python -B swiat/gory_pas_gra/testy/proba_biegu.py <folder wyników POZA repo> [--studio <id>] [--boki]

  B01 bieg od Przybycia do areny Strażnika (PathfindingService + MoveTo): dotarł, czas, ile razy utknął
  B02 --boki: marsz w bok w każdej strefie do niewidzialnych ścian: gracz zostaje na mapie (y ≥ -3, 8 ≤ |z + 700| ≤ 40)
Zdejmuje progi wejścia: ustawia graczowi pokonanych Strażników czterech krain (inaczej gra cofa kota do Lasu; tylko w próbie; znacznik próby chroni zapis).
"""
import json
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
sys.path.insert(0, os.path.join(REPO, "tools"))
from studio_mcp import StudioMCP, first_studio_id  # noqa: E402

X0 = 1100.0
with open(os.path.join(REPO, "swiat", "gory_pas", "krotki", "plan_gor.json"), encoding="utf-8") as _f:
    PLAN = json.load(_f)
with open(os.path.join(REPO, "swiat", "gory_pas", "krotki", "znaczniki.json"), encoding="utf-8") as _f:
    ZN = json.load(_f)
START = next(m for m in ZN["miejsca"] if m["id"] == "przybycie")["punkt_swiat"]
CEL = [START[0] + (PLAN["straznik"]["arena"]["srodek"][0] - next(m for m in PLAN["miejsca"] if m["id"] == "przybycie")["u"]) - 14, -700.0]

BIEG = r'''
local PFS = game:GetService("PathfindingService")
local hrp = game.Players.LocalPlayer.Character.HumanoidRootPart
local hum = hrp.Parent:FindFirstChildOfClass("Humanoid")
local cel = Vector3.new(%f, hrp.Position.Y, %f)
local path = PFS:CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = true, WaypointSpacing = 6 })
local ok = pcall(function() path:ComputeAsync(hrp.Position, cel) end)
local punkty, droga = {}, ok and path.Status == Enum.PathStatus.Success
if droga then for _, w in path:GetWaypoints() do table.insert(punkty, w.Position) end else table.insert(punkty, cel) end
local t0, i, utk, ost, tUtk, minY, gdzie = os.clock(), 1, 0, hrp.Position, os.clock(), 1e9, {}
while i <= #punkty and os.clock() - t0 < 50 do
	local p, q = punkty[i], hrp.Position
	hum:MoveTo(Vector3.new(p.X, q.Y, p.Z))
	if Vector3.new(q.X - p.X, 0, q.Z - p.Z).Magnitude < 2.5 then i += 1 end
	minY = math.min(minY, q.Y)
	if (q - ost).Magnitude > 1 then ost, tUtk = q, os.clock()
	elseif os.clock() - tUtk > 1.5 then utk += 1 tUtk = os.clock() hum.Jump = true table.insert(gdzie, string.format("%%.0f/%%.0f", q.X, q.Z)) end
	task.wait(0.05)
end
hum:MoveTo(hrp.Position)
return game:GetService("HttpService"):JSONEncode({ droga = droga, punktow = #punkty, czas = os.clock() - t0, utkniec = utk, gdzie = gdzie,
	x = hrp.Position.X, y = hrp.Position.Y, z = hrp.Position.Z, minY = minY, predkosc = hum.WalkSpeed })'''

BOK = r'''
local hrp = game.Players.LocalPlayer.Character.HumanoidRootPart
local hum = hrp.Parent:FindFirstChildOfClass("Humanoid")
local w = {}
for _, dz in { -60, 60 } do
	hrp.CFrame = CFrame.new(%f, 6, -700) task.wait(0.4)
	local t0, minY = os.clock(), 1e9
	while os.clock() - t0 < 3.2 do
		hum:MoveTo(Vector3.new(%f, hrp.Position.Y, -700 + dz)) if os.clock() - t0 > 1.6 then hum.Jump = true end
		minY = math.min(minY, hrp.Position.Y) task.wait(0.05)
	end
	table.insert(w, { x = hrp.Position.X, z = hrp.Position.Z, y = hrp.Position.Y, minY = minY })
end
return game:GetService("HttpService"):JSONEncode(w)'''


def main():
    wyj = sys.argv[1]
    os.makedirs(wyj, exist_ok=True)
    sid = sys.argv[sys.argv.index("--studio") + 1] if "--studio" in sys.argv else None
    lista = []
    with StudioMCP(timeout=180) as s:
        sid = sid or first_studio_id(s)

        def call(n, a=None):
            return s.call(n, dict(a or {}, studio_id=sid), timeout=120)

        def luau(kod, dm):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm})
            if r["is_error"]:
                raise RuntimeError(r["text"][:400])
            return r["text"].strip()

        def czekaj(kod, dm, limit):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    if luau(kod, dm) == "tak":
                        return True
                except Exception:  # noqa: BLE001
                    pass
                time.sleep(1)
            return False
        if "Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit")
        try:
            print(call("start_stop_play", {"is_start": True})["text"][:60])
            czekaj('local g = game.Players.LocalPlayer return (g and g.Character and g.Character:FindFirstChild("HumanoidRootPart") and '
                   'workspace:FindFirstChild("GoryPasGra") and workspace.GoryPasGra:GetAttribute("KlientPasaGotowy")) and "tak" or "nie"', "Client", 60)
            luau('local RS = game:GetService("ReplicatedStorage") RS:WaitForChild("ChooseClass"):FireServer("Warrior") task.wait(0.7) '
                 'RS:WaitForChild("ChooseRace"):FireServer("Human") return "ok"', "Client")
            time.sleep(2)
            luau('local g = game.Players:GetPlayers()[1] for _, k in { "Lasu", "Bagna", "Dzungli", "Pustyni" } do g:SetAttribute("PokonalStraznika" .. k, true) end '
                 'for _, k in { "Bagna", "Dzungli", "Pustyni", "Gor" } do g:SetAttribute("WidzialPrzelot" .. k, true) end '
                 # zapis jest w próbie wyłączony, więc serwery krain pamiętają Strażnika same, nie z atrybutu
                 'for _, k in { "LasPasGra", "BagnoPasGra", "DzunglaPasGra", "PustyniaPasGra" } do workspace[k].Sygnaly.SterowaniePasa:Invoke("otworzBrame", g) end '
                 'task.wait(0.5) g.Character:PivotTo(CFrame.new(%f, %f, %f)) return "ok"' % (START[0], START[1] + 4, START[2]), "Server")
            time.sleep(4)
            b = json.loads(luau(BIEG % (CEL[0], CEL[1]), "Client"))
            lista.append(("B01", abs(b["x"] - CEL[0]) < 5 and b["minY"] > -3 and b["utkniec"] <= 1, json.dumps(b)))
            if "--boki" in sys.argv:
                for sek in PLAN["strefy"]:
                    u = sek.get("srodek", [None])[0]
                    if u is None:
                        continue
                    x = X0 + u
                    w = json.loads(luau(BOK % (x, x), "Client"))
                    lista.append(("B02_" + sek["id"], all(q["minY"] > -3 and abs(q["x"] - x) <= 30 and 8 <= abs(q["z"] + 700) <= 40 for q in w), "x %.0f %s" % (x, json.dumps(w))))
        finally:
            print(call("start_stop_play", {"is_start": False})["text"][:60])
    t = "\n".join("%s %s   %s" % (a, "OK" if ok else "BŁĄD", o) for a, ok, o in lista)
    with open(os.path.join(wyj, "bieg.txt"), "w", encoding="utf-8") as f:
        f.write(t + "\n")
    print(t)
    return 0 if lista and all(x[1] for x in lista) else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
