# Dźwięk przy próbach Play (Windows, pycaw): studio_cicho [sek] | studio_glosno — tylko okno Roblox Studio; stan | przywroc — cały komputer
import sys, time
from pycaw.pycaw import AudioUtilities
co = sys.argv[1]
def studio(m, sek=0):
    t0 = time.time()
    while True:
        s = [x for x in AudioUtilities.GetAllSessions() if x.Process and "robloxstudio" in x.Process.name().lower()]
        for x in s:
            x.SimpleAudioVolume.SetMute(1 if m else 0, None)
        if s or time.time() - t0 >= sek:
            return len(s)
        time.sleep(1)
v = AudioUtilities.GetSpeakers().EndpointVolume
if co == "przywroc":
    przed = v.GetMute(); v.SetMute(0, None); print("komputer wyciszony przed:", bool(przed), "teraz:", bool(v.GetMute()), "głośność %d%%" % round(v.GetMasterVolumeLevelScalar() * 100))
elif co == "stan":
    print("komputer wyciszony:", bool(v.GetMute()))
else:
    print(co, "okien dźwięku Studio:", studio(co == "studio_cicho", int(sys.argv[2]) if len(sys.argv) > 2 else 0))
