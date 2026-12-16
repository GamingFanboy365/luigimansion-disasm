#!/usr/bin/env python3
"""Check tools/formats/hvqm4.py against the game's own HVQM4 decoder.

Runs the decoder routines in main.dol (GLME01) under the Unicorn CPU
emulator and compares every decoded frame with the Python reimplementation,
byte for byte. Needs the Unicorn Python package (pip install unicorn) and
the extracted main.dol (orig/GLME01/sys/main.dol after `ninja`).

Usage:
  hvqm4_verify.py MOVIE.h4m [--dol PATH] [--count N]

The game's set-up sequence (fn_801AD340 and its callers) is reproduced:
  fn_801FF09C()               build the clamp / reciprocal tables
  fn_801FF0BC(obj, info)      width, height, chroma subsampling
  fn_801FF0E0(obj)            work-buffer size
  fn_801FF154(obj, work)      plane maps, trees, nest geometry
and then per frame, like fn_801ADDE0:
  fn_801FF5B8(obj, packet, out)              I frame
  fn_801FFAC8(obj, packet, out, prev)        P frame
  fn_801FFAEC(obj, packet, out, older, newer) B frame
Frame buffers are laid out exactly as decode_frames() lays out its pool, so
even reads that stray outside a frame see the same bytes on both sides.
"""

import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "formats"))

from dol import Dol  # noqa: E402
from h4m import H4M  # noqa: E402
import hvqm4  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_PPC, UC_MODE_PPC32, UC_MODE_BIG_ENDIAN
    from unicorn.ppc_const import (UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3, UC_PPC_REG_4,
                                   UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_13,
                                   UC_PPC_REG_LR)
except ImportError:
    sys.exit("this tool needs the unicorn package: pip install unicorn")

SDA_BASE = 0x804D7F60   # r13, set in __start
SDA2_BASE = 0x804E1880  # r2
RETURN = 0x80000100     # sentinel return address (holds "b .")
STACK = 0x817F0000
OBJ, INFO, WORK = 0x80F00000, 0x80F00100, 0x80F01000
PACKET = 0x81600000
POOL = 0x81000000 - 0x80000  # same padding as hvqm4.decode_frames

FN_TABLES, FN_INFO, FN_WORKSIZE, FN_SETUP = 0x801FF09C, 0x801FF0BC, 0x801FF0E0, 0x801FF154
FN_I, FN_P, FN_B = 0x801FF5B8, 0x801FFAC8, 0x801FFAEC


class GameDecoder:
    def __init__(self, dol: Path, width: int, height: int, hs: int, vs: int):
        d = Dol(dol)
        mu = Uc(UC_ARCH_PPC, UC_MODE_PPC32 | UC_MODE_BIG_ENDIAN)
        mu.mem_map(0x80000000, 0x01800000)
        for addr, off, size, _ in d.sections:
            mu.mem_write(addr, d.data[off:off + size])
        mu.mem_write(RETURN, b"\x48\x00\x00\x00")
        self.mu = mu
        mu.mem_write(OBJ, bytes(0x20))
        mu.mem_write(INFO, struct.pack(">HHBB", width, height, hs, vs))
        self.call(FN_TABLES)
        self.call(FN_INFO, OBJ, INFO)
        size = self.call(FN_WORKSIZE, OBJ)
        mu.mem_write(WORK, bytes((size + 31) & ~31))
        self.call(FN_SETUP, OBJ, WORK)

    def call(self, fn: int, *args: int) -> int:
        mu = self.mu
        regs = (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7)
        for r, v in zip(regs, args):
            mu.reg_write(r, v & 0xFFFFFFFF)
        mu.reg_write(UC_PPC_REG_1, STACK)
        mu.reg_write(UC_PPC_REG_2, SDA2_BASE)
        mu.reg_write(UC_PPC_REG_13, SDA_BASE)
        mu.reg_write(UC_PPC_REG_LR, RETURN)
        mu.emu_start(fn, RETURN)
        return mu.reg_read(UC_PPC_REG_3)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("movie", type=Path)
    ap.add_argument("--dol", type=Path, default=ROOT.parent / "orig/GLME01/sys/main.dol")
    ap.add_argument("--count", type=int, default=None, help="stop after N frames")
    args = ap.parse_args()

    m = H4M(args.movie.read_bytes())
    h = m.header
    game = GameDecoder(args.dol, h.width, h.height, h.chroma_h, h.chroma_v)
    dec = hvqm4.Decoder(h.width, h.height, h.chroma_h, h.chroma_v)
    fs = dec.frame_size
    pad, nbuf = 0x80000, 3
    pool = bytearray(pad + nbuf * fs + pad)
    newest = older = None
    done = 0
    for n, (b, p) in enumerate(m.video_packets()):
        if args.count is not None and n >= args.count:
            break
        out = next(i for i in range(nbuf) if i not in (newest, older))
        o = pad + out * fs
        body = p.data[4:]
        game.mu.mem_write(PACKET, body)
        g = lambda i: POOL + pad + i * fs  # noqa: E731
        if p.type == 0x10:
            game.call(FN_I, OBJ, PACKET, g(out))
            dec.decode_intra(body, pool, o)
        elif p.type == 0x20:
            game.call(FN_P, OBJ, PACKET, g(out), g(newest))
            dec.decode_inter(body, pool, o, pad + newest * fs, o)
        else:
            game.call(FN_B, OBJ, PACKET, g(out), g(older), g(newest))
            dec.decode_inter(body, pool, o, pad + older * fs, pad + newest * fs)
        ref = bytes(game.mu.mem_read(g(out), fs))
        if ref != bytes(pool[o:o + fs]):
            bad = sum(1 for x, y in zip(ref, pool[o:o + fs]) if x != y)
            print(f"frame {n} (block {b.index}): {bad} bytes differ")
            return 1
        if p.type != 0x30:
            older, newest = newest, out
        done += 1
        if n % 100 == 0:
            print(f"  {n} frames identical", file=sys.stderr)
    print(f"OK: all {done} frames identical")
    return 0


if __name__ == "__main__":
    sys.exit(main())
