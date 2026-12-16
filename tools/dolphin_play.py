#!/usr/bin/env python3
"""Play the game headlessly in Dolphin from a timed input script.

Dolphin is used as an ordinary program; none of its code or data is part of
this repository. Input goes through Dolphin's named-pipe controller backend
(Linux), and the JIT perf map it writes can be fed to tools/coverage.py.

One-time setup, in the Dolphin user folder given with --user:
  mkfifo <user>/Pipes/pad1
  <user>/Config/GCPadNew.ini:
    [GCPad1]
    Device = Pipe/0/pad1
    Buttons/A = `Button A`     (likewise B X Y Z Start)
    Main Stick/Up = `Axis MAIN Y -`   Main Stick/Down = `Axis MAIN Y +`
    Main Stick/Left = `Axis MAIN X -` Main Stick/Right = `Axis MAIN X +`
    Triggers/L = `Button L`    Triggers/R = `Button R`
    D-Pad/Up = `Button D_UP`   (likewise D_DOWN D_LEFT D_RIGHT)

Script lines are "<seconds> <command>", where command is a Dolphin pipe
command (PRESS A, RELEASE A, SET MAIN <x 0..1> <y 0..1>, with 0.5 neutral), or
  TAP <button>                    press for 0.15 s
  MASH <button> <count> <period>  repeated taps
Times are wall-clock seconds after Dolphin starts.

Example:
  python3 tools/dolphin_play.py script.txt 150 out/ \\
      --dolphin ~/dolphin/build/Binaries/dolphin-emu-nogui --user ~/dolphin-user \\
      --disc "Luigi's Mansion (USA).rvz"
  python3 tools/coverage.py out/perf-*.map
"""

import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import time


def load_script(path):
    events = []
    for line in open(path):
        line = line.split("#")[0].strip()
        if not line:
            continue
        t, cmd = line.split(None, 1)
        t = float(t)
        p = cmd.split()
        if p[0] == "TAP":
            events += [(t, f"PRESS {p[1]}"), (t + 0.15, f"RELEASE {p[1]}")]
        elif p[0] == "MASH":
            n, period = int(p[2]), float(p[3])
            for i in range(n):
                events += [(t + i * period, f"PRESS {p[1]}"), (t + i * period + 0.15, f"RELEASE {p[1]}")]
        else:
            events.append((t, cmd))
    return sorted(events)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("seconds", type=float)
    ap.add_argument("out")
    ap.add_argument("--dolphin", required=True)
    ap.add_argument("--user", required=True)
    ap.add_argument("--disc", required=True)
    ap.add_argument("--video", default="OGL", help="OGL (dumps every 30th frame as PNG) or Null")
    ap.add_argument("--cheats", action="store_true", help="enable the user folder's GameSettings cheats")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    frames = os.path.join(args.user, "Dump", "Frames")
    shutil.rmtree(frames, ignore_errors=True)
    events = load_script(args.script)

    cmd = [args.dolphin, "-u", args.user, "-p", "headless", "-v", args.video, "-a", "HLE",
           "-C", f"Dolphin.Core.PerfMapDir={os.path.abspath(args.out)}",
           "-C", "GFX.Hacks.XFBToTextureEnable=False"]
    if args.cheats:
        cmd += ["-C", "Dolphin.Core.EnableCheats=True"]
    if args.video != "Null":
        cmd += ["-C", "Dolphin.Movie.DumpFrames=True", "-C", "Dolphin.Movie.DumpFramesSilent=True",
                "-C", "GFX.Settings.DumpFramesAsImages=True"]
    cmd += ["-e", args.disc]
    log = open(os.path.join(args.out, "dolphin.log"), "w")
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                            env={**os.environ, "EGL_PLATFORM": "surfaceless"})
    time.sleep(3)
    if proc.poll() is not None:
        sys.exit("dolphin exited early; see dolphin.log")
    pipe = os.fdopen(os.open(os.path.join(args.user, "Pipes", "pad1"), os.O_WRONLY | os.O_NONBLOCK), "w")

    kept = 0

    def prune():
        nonlocal kept
        for f in glob.glob(os.path.join(frames, "framedump_*.png")):
            n = int(re.findall(r"_(\d+)\.png", f)[0])
            if n % 30:
                try:
                    os.remove(f)
                except FileNotFoundError:
                    pass
            else:
                shutil.move(f, os.path.join(args.out, f"f{n:06d}.png"))
                kept += 1

    start = time.time()
    i = 0
    last_prune = 0.0
    while time.time() - start < args.seconds and proc.poll() is None:
        now = time.time() - start
        while i < len(events) and events[i][0] <= now:
            pipe.write(events[i][1] + "\n")
            pipe.flush()
            i += 1
        if now - last_prune > 2:
            prune()
            last_prune = now
        time.sleep(0.02)
    proc.terminate()
    try:
        proc.wait(10)
    except subprocess.TimeoutExpired:
        proc.kill()
    prune()
    print(f"kept {kept} frames, sent {i} input events")
    return 0


if __name__ == "__main__":
    sys.exit(main())
