"""Stopklatka ujęcia z własnej kamery — do obejrzenia z bliska miejsca, które wskazał wykrywacz (kolizje.py).

    python -B swiat/zapowiedz_film/kadr_pomocniczy.py <studio_id> <wyj.jpg> "n:t:px,py,pz:cx,cy,cz[:fov]" …

n:t = ujęcie i czas, potem pozycja kamery i punkt, na który patrzy (współrzędne świata). Play musi trwać.
Na czas zrzutu podmienia Film.ustawKamere (film sam ustawia kamerę w każdej klatce) i na końcu ją przywraca.
"""
import os, sys, io
sys.path.insert(0, "tools")
from studio_mcp import StudioMCP
from PIL import Image
sid, wyj = sys.argv[1], sys.argv[2]
kafle = []
with StudioMCP() as m:
    for i, a in enumerate(sys.argv[3:]):
        cz = a.split(":")
        n, t, p, c = cz[0], cz[1], cz[2], cz[3]
        fov = cz[4] if len(cz) > 4 else "40"
        kod = """
local F = game.ReplicatedStorage.FilmZapowiedz
local U = require(F.%s)
local Film = require(F.Film)
if not _G.__kamOryg then _G.__kamOryg = Film.ustawKamere end
local cam = workspace.CurrentCamera
Film.ustawKamere = function()
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = %s
	cam.CFrame = CFrame.lookAt(Vector3.new(%s), Vector3.new(%s)) * CFrame.Angles(0, 0, math.rad(-90))
end
U.stopklatka(%s, %s)
local RS = game:GetService("RunService")
for _ = 1, 8 do RS.PreRender:Wait() RS.Heartbeat:Wait() end
return "ok"
""" % (os.environ.get("FILM_MODUL", "Ujecia"), fov, p, c, n, t)
        r = m._call("execute_luau", {"studio_id": sid, "code": kod, "datamodel_type": "Client"}, 120)
        c = m._call("screen_capture", {"studio_id": sid, "datamodel_type": "Client", "capture_id": "ZB_%d" % i}, 60)
        im = Image.open(io.BytesIO(c["images"][0])).convert("RGB")
        kafle.append((a, im))
        print(i, a, r["text"][:80], im.size)
with StudioMCP() as m:
    m._call("execute_luau", {"studio_id": sid, "code": 'local Film = require(game.ReplicatedStorage.FilmZapowiedz.Film) if _G.__kamOryg then Film.ustawKamere = _G.__kamOryg end return "przywrocono"', "datamodel_type": "Client"}, 60)
W = 520
tiles = []
for a, im in kafle:
    im = im.transpose(Image.Transpose.ROTATE_270)
    tiles.append(im.resize((W, int(W * im.height / im.width))))
out = Image.new("RGB", (W * len(tiles), max(t.height for t in tiles)))
for i, t in enumerate(tiles):
    out.paste(t, (W * i, 0))
out.save(wyj, quality=85)
print(wyj, out.size)
