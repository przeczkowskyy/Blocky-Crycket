"""Wspólna część podglądu poza Studio: składa parę modułów z namiastką API (rbx.luau) i uruchamia Luau CLI. Uruchamiaj podglad_gry.py.
Potrzebny program luau (github.com/luau-lang/luau, wydanie) w PATH albo w zmiennej LUAU."""
import os, subprocess
TU = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(TU)), "zrodla", "pojedynek")
LUAU = os.environ.get("LUAU") or "luau"


def pliki(atak, obrona):  # tak samo składa parę Skladanka.luau: wspólne, potem strzał, potem obrona
    w = {}
    for d in ("Wspolne", os.path.join("Ataki", atak), os.path.join("Obrony", obrona)):
        for f in sorted(os.listdir(os.path.join(P, d))):
            w[f[:-5]] = os.path.join(P, d, f)
    return w


def sklej(atak, obrona, kon, kod):
    out = [open(os.path.join(TU, "rbx.luau"), encoding="utf-8").read()]
    out.append('local MOD, WCZ = {}, {}\nlocal require')
    out.append('local KORZEN = setmetatable({ Name = "Para%s" }, { __index = function(_, k) return { _mod = k } end })' % kon)
    out.append('function require(m) local n = m._mod if WCZ[n] == nil then assert(MOD[n], "brak modułu " .. tostring(n)) WCZ[n] = MOD[n]({ Parent = KORZEN, Name = n }) end return WCZ[n] end')
    for n, f in pliki(atak, obrona).items():
        s = open(f, encoding="utf-8").read()
        out.append('MOD["init"] = function() local script = KORZEN\n%s\nend' % s if n == "init" else 'MOD["%s"] = function(script)\n%s\nend' % (n, s))
    out.append(kod)
    return "\n".join(out)


def luau(plik, wy, limit=170):
    with open(wy, "w", encoding="utf-8") as f:
        r = subprocess.run([LUAU, "--codegen", "-O2", plik], stdout=f, stderr=subprocess.PIPE, text=True, encoding="utf-8", timeout=limit)
    return r.stderr
