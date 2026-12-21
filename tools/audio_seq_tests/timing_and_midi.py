"""Tick simulation and MIDI export of every music sequence.

usage: timing_and_midi.py JaiInit.aaf JaiArcS.arc

For each sequence except entry 0 (the sound-effect sequence only waits for
the game): simulate, write the MIDI file to a temporary folder, read it back
with the small reader below and compare with the simulation. For sequences
whose root track is a straight line of commands, the end tick is recomputed
here from the listing alone (sum of the root's waits).
"""
import shutil
import struct
import sys
import tempfile
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "formats"))
import jaiseq as J

fails = 0
def check(ok, text):
    global fails
    print(("PASS " if ok else "FAIL ") + text)
    fails += 0 if ok else 1

def read_midi(raw):
    """Minimal standard MIDI file reader: returns (format, division, tracks);
    a track is a list of (tick, status, data bytes)."""
    assert raw[:4] == b"MThd" and struct.unpack(">I", raw[4:8])[0] == 6
    fmt, ntrk, div = struct.unpack(">HHH", raw[8:14])
    p = 14
    tracks = []
    for _ in range(ntrk):
        assert raw[p:p + 4] == b"MTrk"
        n = struct.unpack(">I", raw[p + 4:p + 8])[0]
        q, end = p + 8, p + 8 + n
        tick = 0
        ev = []
        while q < end:
            d = 0
            while True:
                b = raw[q]; q += 1
                d = (d << 7) | (b & 0x7F)
                if not b & 0x80:
                    break
            tick += d
            st = raw[q]; q += 1
            assert st & 0x80, "running status is not written by the exporter"
            if st == 0xFF:
                typ = raw[q]; ln = raw[q + 1]
                ev.append((tick, 0xFF, bytes([typ]) + raw[q + 2:q + 2 + ln]))
                q += 2 + ln
            else:
                ln = 1 if st & 0xF0 in (0xC0, 0xD0) else 2
                ev.append((tick, st, raw[q:q + ln]))
                q += ln
        assert q == end
        tracks.append(ev)
        p = end
    assert p == len(raw)
    return fmt, div, tracks

def straight_root_ticks(data):
    """End tick of the root track if it is a straight line: only waits,
    track opens, tempo/timebase, ramps, register writes, then `end`."""
    pc, ticks = 0, 0
    while True:
        ins = J.decode(data, pc)
        if ins.kind == "wait":
            ticks += ins.f["ticks"] or 1
        elif ins.kind in ("ramp", "reg"):
            pass
        elif ins.kind == "cmd" and ins.name in ("open_track", "tempo", "timebase", "callback"):
            pass
        elif ins.kind == "cmd" and ins.name == "end":
            return ticks
        else:
            return None
        pc += ins.size

aaf, arc, barc, table = J.load(sys.argv[1], sys.argv[2])
tmp = Path(tempfile.mkdtemp())
n = warn = 0
bad = Counter()
straight = straight_ok = 0
reasons = Counter()
notes = 0
for e in J.distinct_entries(barc):
    if e["index"] == 0:
        continue
    data = arc[e["offset"]:e["offset"] + e["size"]]
    sim = J.Simulation(data).run()
    out = tmp / ("%d.mid" % e["index"])
    stats = J.write_midi(sim, str(out))
    fmt, div, tracks = read_midi(out.read_bytes())
    n += 1
    notes += sim.note_count
    reasons[sim.reason.split(" (")[0]] += 1
    warn += sum(sim.warnings.values())
    if fmt != 1 or len(tracks) != 1 + stats["tracks"] or div != stats["ppq"]:
        bad["header"] += 1
    if any(not t or t[-1][1] != 0xFF or t[-1][2] != b"\x2f" or t[-1][0] != sim.end_tick for t in tracks):
        bad["track end tick"] += 1
    ons = offs = 0
    balanced = True
    for t in tracks:
        open_notes = Counter()
        for tick, st, d in t:
            if st & 0xF0 == 0x90 and d[1]:
                ons += 1
                open_notes[(st & 0xF, d[0])] += 1
            elif st & 0xF0 == 0x80:
                offs += 1
                open_notes[(st & 0xF, d[0])] -= 1
                balanced &= open_notes[(st & 0xF, d[0])] >= 0
        balanced &= not any(open_notes.values())
    if ons != sim.note_count or offs != ons:
        bad["note count"] += 1
    if not balanced:
        bad["note on/off pairing"] += 1
    # play time from the file's own tempo map against the simulation's
    tempo_ev = [(tick, int.from_bytes(d[1:], "big")) for tick, st, d in tracks[0]
                if st == 0xFF and d[0] == 0x51]
    secs, last, us = 0.0, 0, 500000
    for tick, v in tempo_ev:
        secs += (tick - last) * us / div / 1e6
        last, us = tick, v
    secs += (sim.end_tick - last) * us / div / 1e6
    ref = J.simulated_seconds(sim)
    if abs(secs - ref) > 0.002 * max(ref, 1.0):
        bad["play time"] += 1
    exp = straight_root_ticks(data)
    if exp is not None and sim.reason == "root track ended":
        straight += 1
        # the root ends in the tick its last wait runs out; it started at tick 0
        straight_ok += exp == sim.end_tick
check(n == len(J.distinct_entries(barc)) - 1 and n > 0, "all %d music sequences simulated and exported" % n)
check(warn == 0, "the simulation met nothing it does not model (%d warnings)" % warn)
check(reasons["tick limit"] == 0 and reasons["a track runs without waiting"] == 0,
      "every run stops by itself: %s" % dict(reasons))
for k in ("header", "track end tick", "note count", "note on/off pairing", "play time"):
    check(bad[k] == 0, "MIDI read back: %s agrees with the simulation in all files (%d differ)" % (k, bad[k]))
check(straight > 0 and straight == straight_ok,
      "%d sequences with a straight-line root: end tick = sum of the root's waits" % straight)
print("INFO %d notes exported in total" % notes)
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(1 if fails else 0)
