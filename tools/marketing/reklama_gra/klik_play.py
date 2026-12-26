import sys, time, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rek
def klik(r):
    """Zamyka ekran wyboru kota przyciskiem PLAY (jak gracz). Ekran pokazuje się dopiero po wczytaniu gry, a otwarty wyłącza wszystkie inne (także pasek czasu)."""
    for _ in range(40):
        s = r.luau('local p = game:GetService("Players").LocalPlayer local g = p.PlayerGui:FindFirstChild("ClassSelect") '
                   'return tostring(p:GetAttribute("LoadingDone") == true and g ~= nil and g.Enabled)')
        if s == "true":
            break
        time.sleep(0.5)
    time.sleep(1.0)
    for _ in range(6):
        s = r.luau('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("ClassSelect") if not g or not g.Enabled then return "zamkniety" end '
                   'local b = g.PlayButton local p = b.AbsolutePosition + b.AbsoluteSize/2 local i = game:GetService("GuiService"):GetGuiInset() '
                   'return string.format("%d %d %d %d", p.X, p.Y, i.X, i.Y)')
        if s == "zamkniety":
            return True
        x, y, ix, iy = [int(v) for v in s.split()]
        print("PLAY w", x, y, "inset", ix, iy)
        for dy in (iy, 0):
            r.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "moveTo", "x": x, "y": y + dy}, {"action": "wait", "wait_time_ms": 150},
                {"action": "mouseButtonClick", "mouse_button": "left"}, {"action": "wait", "wait_time_ms": 900}]})
            s = r.luau('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("ClassSelect") return tostring(g and g.Enabled)')
            print("po kliku dy", dy, "->", s)
            if s != "true":
                return True
        time.sleep(1)
    return False
if __name__ == "__main__":
    with rek.Rek() as r:
        print(klik(r))
        time.sleep(1.0)
        print(r.luau('local w = {} for _, g in game:GetService("Players").LocalPlayer.PlayerGui:GetChildren() do if g:IsA("ScreenGui") and g.Enabled then table.insert(w, g.Name .. ":" .. g.DisplayOrder) end end return table.concat(w, ", ") .. " klasa " .. tostring(game:GetService("Players").LocalPlayer:GetAttribute("Class")) .. " rasa " .. tostring(game:GetService("Players").LocalPlayer:GetAttribute("Race")) .. " kam " .. workspace.CurrentCamera.CameraType.Name'))
