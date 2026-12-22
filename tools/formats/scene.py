#!/usr/bin/env python3
"""Decode the cutscene files: `.cmn`, `.pth`, `.lig`, `.scd` and `.sco`.

usage: scene.py info FILE [...]          what is in the file
       scene.py json FILE [OUT.json]     every field and key
       scene.py csv FILE [OUT.csv]       the curves, one row per frame (30 per second)
       scene.py check DIR                parse every such file below DIR and test it

  .cmn  camera of an event          EvtCamera_EvalKeys (0x80024168)
  .pth  movement of a character     ObjArcPth_Eval (0x800F405C)
  .lig  lights of an event          DemoLight_UpdateKeyed (0x800F39C4 and on)
  .scd  camera, ambient colours, lights and fog of a scene, as curves
  .sco  the same scene's settings: what is on, and values added to the curves
                                    Sco_EvalCamera (0x801156FC) to Sco_EvalFog (0x80116220)

Every curve is a 6-byte track {u16 count, u16 first, u16 stride} into a table of
f32 or s16 values. Stride 1 is a constant; otherwise a key is time, value and
slope, or time, value, slope in and slope out when the stride is 4. Count 0 means
that the curve is not there.
See docs/format_scene.md.
"""
import argparse
import csv
import json
import struct
import sys
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Tuple

ENDINGS = ('.cmn', '.pth', '.lig', '.scd', '.sco')
XYZ = ('x', 'y', 'z')
CAMERA = tuple(f'eye_{a}' for a in XYZ) + tuple(f'target_{a}' for a in XYZ) + ('roll', 'fov', 'near', 'far')


class SceneError(Exception):
    pass


class Track(NamedTuple):
    stride: int
    keys: Tuple[Tuple[float, ...], ...]
    present: bool = True

    def at(self, frame: float) -> float:
        """KeyEval_F32 (0x800F1C58): Hermite curve, slopes in units per second."""
        if self.stride == 1:
            return self.keys[0][0]
        n = next((i for i, k in enumerate(self.keys) if k[0] >= frame), len(self.keys))
        if n == 0 or n == len(self.keys):
            return self.keys[min(n, len(self.keys) - 1)][1]
        a, b = self.keys[n - 1], self.keys[n]
        span = (b[0] - a[0]) / 30
        s = (frame - a[0]) / 30 / span
        out = a[3] if self.stride == 4 else a[2]
        return ((2 * s**3 - 3 * s**2 + 1) * a[1] + (3 * s**2 - 2 * s**3) * b[1]
                + span * ((s**3 - 2 * s**2 + s) * out + (s**3 - s**2) * b[2]))


class Reader:
    def __init__(self, data: bytes):
        self.data = data
        self.used: Dict[Tuple[int, str], int] = {}     # value table -> end of the part in use

    def get(self, fmt: str, off: int):
        size = struct.calcsize('>' + fmt)
        if off < 0 or off + size > len(self.data):
            raise SceneError(f'read outside the file at {off:#x}')
        v = struct.unpack_from('>' + fmt, self.data, off)
        return v[0] if len(v) == 1 else v

    def name(self, off: int) -> str:
        return self.data[off:off + 16].split(b'\0')[0].decode('shift_jis', 'replace')

    def track(self, off: int, table: int, kind: str) -> Track:
        count, first, stride = self.get('HHH', off)
        if stride not in (1, 3, 4) or (stride == 1) != (count < 2):
            raise SceneError(f'bad track at {off:#x}: {count} {first} {stride}')
        size = 4 if kind == 'f' else 2
        if count == 0:          # not present; the game would still read the value at `first`
            return Track(1, ((self.get(kind, table + size * first),),), False)
        end = table + size * (first + count * stride)
        self.used[table, kind] = max(self.used.get((table, kind), table), end)
        vals = [self.get(kind, table + size * (first + i)) for i in range(count * stride)]
        return Track(stride, tuple(tuple(vals[i:i + stride]) for i in range(0, len(vals), stride)))

    def tracks(self, names, off: int, table: int, kind: str) -> Dict[str, Track]:
        return {n: self.track(off + 6 * i, table, kind) for i, n in enumerate(names)}


def _light_tracks(r: Reader, off: int, floats: int, shorts: int) -> Dict[str, Track]:
    """The track block shared by .lig (light + 8) and .scd (light + 0x14)."""
    names = [f'pos_{a}' for a in XYZ] + [f'target_{a}' for a in XYZ]
    names += ['cone_angle', 'unread_24', 'attn_a', 'attn_b']
    t = r.tracks(names, off, floats, 'f')
    t.update(r.tracks(('red', 'green', 'blue', 'unread_4E'), off + 0x3C, shorts, 'h'))
    return t


def parse(name: str, data: bytes) -> dict:
    """{'frames', 'groups': [{'name', 'fields', 'tracks'}], 'end'} of one file."""
    ext = Path(name).suffix.lower()
    r, groups, end = Reader(data), [], 0

    def add(title: str, tracks: Optional[Dict[str, Track]] = None, **fields) -> None:
        groups.append({'name': title, 'fields': fields, 'tracks': tracks or {}})

    if ext == '.sco':
        return _parse_sco(r)
    frames = r.get('H', 0)
    if ext == '.cmn':
        add('camera', r.tracks(CAMERA, 4, 0x44, 'f'), aspect=r.get('f', 0x40))
    elif ext == '.pth':
        floats, shorts = r.get('II', 0x28)
        t = r.tracks([f'pos_{a}' for a in XYZ], 4, floats, 'f')
        t.update(r.tracks([f'rot_{a}' for a in XYZ], 0x16, shorts, 'h'))
        add('path', t)
    elif ext == '.lig':
        count = r.get('H', 2)
        lights, floats, shorts = r.get('III', 4)
        for i in range(count):
            o = lights + 0x5C * i
            flags, a, b = r.get('HHH', o)
            add(f'light {i}', _light_tracks(r, o + 8, floats, shorts), flags=flags, u16_2=a, u16_4=b)
    elif ext == '.scd':
        n_amb, n_light = r.get('HH', 2)
        cam, amb, lights, fog, floats, shorts = r.get('6I', 8)
        if cam:
            add('camera', r.tracks(CAMERA, cam + 4, floats, 'f'), aspect=r.get('f', cam))
        for i in range(n_amb):
            o = amb + 0x24 * i
            add(f'ambient {i}', r.tracks(('red', 'green', 'blue'), o + 0x10, shorts, 'h'), name=r.name(o))
        for i in range(n_light):
            o = lights + 0x68 * i
            add(f'light {i}', _light_tracks(r, o + 0x14, floats, shorts), name=r.name(o), type=r.get('H', o + 0x10))
        if fog:
            t = r.tracks(('red', 'green', 'blue', 'alpha'), fog, shorts, 'h')
            t.update(r.tracks(('start', 'end'), fog + 0x18, floats, 'f'))
            add('fog', t)
    else:
        raise SceneError(f'{name}: not one of {" ".join(ENDINGS)}')
    end = max([max(r.used.values(), default=0)] + ([0x20] if ext == '.scd' else []))
    return {'frames': frames, 'groups': groups, 'end': end}


def _parse_sco(r: Reader) -> dict:
    head = {'frame_step': r.get('f', 0), 'texture_ambient_alpha': r.get('B', 0x290)}
    groups = [{'name': 'head', 'fields': head, 'tracks': {}}]

    def add(title, **f):
        groups.append({'name': title, 'fields': f, 'tracks': {}})
    c = r.get('hh10f', 4)
    add('camera', curve=c[0], flags=c[1], eye=c[2:5], target=c[5:8], roll=c[8], aspect=c[9], fov=c[10], near=c[11],
        far=r.get('f', 0x30))
    for i in range(2):
        a = r.get('5h', 0x34 + 12 * i)
        add(f'ambient {i}', curve=a[0], flags=a[1], color=a[2:5])
    for i in range(8):
        o = 0x4C + 0x38 * i
        a = r.get('hhII6f3h', o)
        add(f'light {i}', curve=a[0], flags=a[1], spot_function=a[2], distance_function=a[3], pos=a[4:7],
            target=a[7:10], color=a[10:13], cone_angle=r.get('f', o + 0x2C), distance=r.get('f', o + 0x30),
            brightness=r.get('f', o + 0x34))
    a = r.get('hhI4B4hffHH', 0x20C)
    add('fog', curve=a[0], flags=a[1], type=a[2], range_adjust=a[3], color=a[7:11], start=a[11], end=a[12],
        range_center=a[13], u16_1E=a[14])
    a = r.get('hh9f4h', 0x22C)
    add('shadow light', curve=a[0], flags=a[1], eye=a[2:5], target=a[5:8], cone_angle=a[8], scale=a[9:11],
        color=a[11:15])
    a = r.get('hh11fhh', 0x25C)
    add('texture camera', curve=a[0], flags=a[1], eye=a[2:5], target=a[5:8], roll=a[8], aspect=a[9], fov=a[10],
        near=a[11], far=a[12], actor=a[13], texture=a[14])
    return {'frames': 0, 'groups': groups, 'end': 0x294}


def problems(name: str, data: bytes) -> List[str]:
    try:
        d = parse(name, data)
    except (SceneError, struct.error) as e:
        return [str(e)]
    out = []
    for g in d['groups']:
        for n, t in g['tracks'].items():
            times = [k[0] for k in t.keys] if t.stride > 1 else []
            if times != sorted(times):
                out.append(f'{g["name"]} {n}: key times not in order')
    size = d['end']
    pad = data[size:]
    if any(pad) or len(pad) >= 32:
        out.append(f'{len(pad)} bytes left after {size:#x}')
    return out


def rows(d: dict) -> List[List]:
    head = ['frame'] + [f'{g["name"]}.{n}' for g in d['groups'] for n, t in g['tracks'].items() if t.present]
    ts = [t for g in d['groups'] for t in g['tracks'].values() if t.present]
    return [head] + [[f] + [round(t.at(f), 5) for t in ts] for f in range(d['frames'] + 1)]


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=('info', 'json', 'csv', 'check'))
    ap.add_argument('path', type=Path, nargs='+')
    a = ap.parse_args(argv)
    if a.cmd == 'check':
        files = sorted(p for p in a.path[0].rglob('*') if p.suffix.lower() in ENDINGS and p.is_file())
        bad = 0
        for p in files:
            for m in problems(p.name, p.read_bytes()):
                bad += 1
                print(f'{p}: {m}')
        print(f'{len(files)} files, {bad} problems')
        return 1 if bad or not files else 0
    if a.cmd == 'info':
        for p in a.path:
            d = parse(p.name, p.read_bytes())
            print(f'{p}\n  {d["frames"]} frames')
            for g in d['groups']:
                moving = [n for n, t in g['tracks'].items() if t.stride > 1]
                print(f'  {g["name"]}: {g["fields"]}' + (f' moving: {", ".join(moving)}' if moving else ''))
        return 0
    d = parse(a.path[0].name, a.path[0].read_bytes())
    out = a.path[1].open('w', newline='', encoding='utf-8') if len(a.path) > 1 else sys.stdout
    if a.cmd == 'json':
        json.dump(to_json(d), out, indent=1, ensure_ascii=False)
    else:
        csv.writer(out).writerows(rows(d))
    return 0


def to_json(d: dict) -> dict:
    return {'frames': d['frames'], 'groups': [
        {'name': g['name'], **g['fields'],
         'tracks': {n: t.keys[0][0] if t.stride == 1 else [list(k) for k in t.keys]
                    for n, t in g['tracks'].items() if t.present}}
        for g in d['groups']]}


if __name__ == '__main__':
    sys.exit(main())
