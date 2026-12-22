#!/usr/bin/env python3
"""Decode the animation sound files (`.bas`): which sound plays at which frame.

usage: bas.py info FILE [...]       the keys as a table
       bas.py tsv FILE [OUT.tsv]    the same, tab separated
       bas.py check DIR             parse every .bas below DIR and test it

A .bas file belongs to the animation of the same name. The JAIAnimeSound
functions (0x8019B480-0x8019BDD8) read it:

    +0 u16 number of keys     +2 u8 0x0A, 0x0B or 0x0C (not read)     +3 zero to +8
    then 0x20 bytes per key:
    +00 u32 sound id          +04 f32 frame        +08 f32 end frame (same as frame: no end)
    +0C f32 pitch             +10 u32 flags        +14 u8 volume (127 = full)
    +15 s8 pitch by speed     +16 u8 loop number   +17 u8 pan (64 = centre)
    +18 s8 volume by speed    +19 zero

Four of Luigi's files have an older layout (u32 count, 0x14 bytes per key). The
game reads their count as 0 and plays nothing. See docs/format_bas.md.
"""
import argparse
import struct
import sys
from pathlib import Path
from typing import List, NamedTuple, Optional, Tuple

FLAGS = ((0x01, 'not backwards'), (0x02, 'not forwards'), (0x04, 'stop with the animation'), (0x08, 'one loop only'),
         (0x10, 'stop at the end frame'), (0x20, 'wait while the animation stands still'))
COLUMNS = ('sound', 'frame', 'end', 'pitch', 'flags', 'volume', 'pitch_by_speed', 'loop', 'pan', 'volume_by_speed')


class Key(NamedTuple):
    sound: int
    frame: float
    end: float
    pitch: float
    flags: int
    volume: int
    pitch_by_speed: int
    loop: int
    pan: int
    volume_by_speed: int


class BasError(Exception):
    pass


def parse(data: bytes) -> Tuple[List[Key], bool]:
    """Keys, and whether the file has the old layout."""
    n = struct.unpack_from('>H', data)[0]
    if n and len(data) == 8 + 0x20 * n:
        return [Key(*struct.unpack_from('>IfffIBbBBb', data, 8 + 0x20 * i)) for i in range(n)], False
    n = struct.unpack_from('>I', data)[0]
    if n and len(data) == 4 + 0x14 * n:
        out = []
        for i in range(n):
            sound, frame, end, vol, pitch = struct.unpack_from('>IffB3xf', data, 4 + 0x14 * i)
            out.append(Key(sound, frame, end, pitch, 0, vol, 0, 0, 64, 0))
        return out, True
    raise BasError(f'{len(data)} bytes do not fit a count of {n}')


def problems(data: bytes) -> List[str]:
    try:
        keys, old = parse(data)
    except (BasError, struct.error) as e:
        return [str(e)]
    out = []
    if [k.frame for k in keys] != sorted(k.frame for k in keys):
        out.append('frames not in order')
    if any(k.volume > 127 or k.pan > 127 or not 0 <= k.pitch < 16 for k in keys):
        out.append('volume, pan or pitch out of range')
    if not old and (data[2] not in (10, 11, 12) or any(data[3:8])
                    or any(any(data[8 + 0x20 * i + 0x19:8 + 0x20 * i + 0x20]) for i in range(len(keys)))
                    or any(k.flags >> 6 for k in keys)):
        out.append('unexpected bytes')
    return out


def table(keys: List[Key]) -> List[List[str]]:
    return [list(COLUMNS)] + [[f'{k.sound:04X}', f'{k.frame:g}', f'{k.end:g}', f'{k.pitch:.4g}', f'{k.flags:02X}']
                              + [str(v) for v in k[5:]] for k in keys]


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=('info', 'tsv', 'check'))
    ap.add_argument('path', type=Path, nargs='+')
    a = ap.parse_args(argv)
    if a.cmd == 'check':
        files, bad, old, keys = sorted(a.path[0].rglob('*.bas')), 0, 0, 0
        for p in files:
            d = p.read_bytes()
            for m in problems(d):
                bad += 1
                print(f'{p}: {m}')
            try:
                k, o = parse(d)
                keys, old = keys + len(k), old + o
            except (BasError, struct.error):
                pass
        print(f'{len(files)} files, {keys} keys, {old} in the old layout, {bad} problems')
        return 1 if bad or not files else 0
    if a.cmd == 'tsv':
        text = '\n'.join('\t'.join(r) for r in table(parse(a.path[0].read_bytes())[0])) + '\n'
        if len(a.path) > 1:
            a.path[1].write_text(text, encoding='utf-8')
        else:
            sys.stdout.write(text)
        return 0
    for p in a.path:
        keys, old = parse(p.read_bytes())
        print(p, '(old layout: silent in the game)' if old else '')
        for r in table(keys):
            print('  ' + ' '.join(f'{c:>15}' for c in r))
        for bit, text in FLAGS:
            if any(k.flags & bit for k in keys):
                print(f'  flag {bit:02X}: {text}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
