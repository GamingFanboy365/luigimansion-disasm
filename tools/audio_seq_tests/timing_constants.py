"""Constants behind the tick rate, read from main.dol.

usage: timing_constants.py main.dol

AudioSeqTrack_UpdateTempo (0x801A7180) computes
    ticks per sub-frame = tempo * timebase / (60.0 * output rate / 80.0)
AudioSeqTrack_RootTick is an early frame callback; AudioDsp_SfrUpdate runs
those, and AudioThread_Main calls it once per sub-frame: 7 sub-frames per
560-sample frame, i.e. every 80 samples. Then
    ticks per second = tempo * timebase / 60
whatever the output rate is. Proves the constants the tool relies on.
"""
import struct
import sys
from pathlib import Path

fails = 0
def check(ok, text):
    global fails
    print(("PASS " if ok else "FAIL ") + text)
    fails += 0 if ok else 1

dol = Path(sys.argv[1]).read_bytes()
offs = struct.unpack(">18I", dol[0x00:0x48])
addrs = struct.unpack(">18I", dol[0x48:0x90])
sizes = struct.unpack(">18I", dol[0x90:0xD8])
def read(addr, n):
    for o, a, s in zip(offs, addrs, sizes):
        if s and a <= addr and addr + n <= a + s:
            return dol[o + addr - a:o + addr - a + n]
    raise SystemExit("address %08X not in the file" % addr)
u32 = lambda a: struct.unpack(">I", read(a, 4))[0]
f32 = lambda a: struct.unpack(">f", read(a, 4))[0]

rate = f32(0x804D7900)
subframes, frame = u32(0x804D7904), u32(0x804D7908)
c60, c80 = f32(0x804DD3D4), f32(0x804DD3D8)
check(subframes == 7 and frame == 560, "sub-frames per frame %d, samples per frame %d" % (subframes, frame))
check(frame / subframes == c80 == 80.0, "samples per sub-frame = the 80.0 used by the tempo formula")
check(c60 == 60.0, "the other constant of the tempo formula is 60.0")
check(abs(rate - 32028.5) < 0.01, "output rate %.2f Hz -> %.2f sub-frames per second" % (rate, rate / c80))
tempo, timebase = 120, 48
per_sub = tempo * timebase / (c60 * rate / c80)
check(abs(per_sub * rate / c80 - tempo * timebase / 60) < 1e-6,
      "defaults tempo 120, timebase 48: %.5f ticks per sub-frame = %.1f ticks per second" % (
          per_sub, per_sub * rate / c80))
sys.exit(1 if fails else 0)
