#!/usr/bin/env python3
"""Audio init file (AudioRes/JaiInit.aaf): command list, wave systems, instrument banks.

Everything is big-endian. The file starts with a list of 32-bit commands
read by AudioSys_LoadInitAaf (0x8018EA8C); offsets in the list are relative
to the file start, offsets inside a chunk are relative to that chunk.

  id 0  end of list
  id 1  sound table: offset, size, third word (non-zero selects a long form
        with two more offset/size pairs; the game's file uses the short form)
  id 2  instrument banks: {offset, size, flag} * n, then a zero word
  id 3  wave systems:     {offset, size, flag} * n, then a zero word
        flag 0 = wave data loaded in the first pass, 1 = in the second pass
  id 4  sequence archive index ("BARC"): {offset, size} * n, zero word
  id 5  stream file table:               {offset, size} * n, zero word
  id 6  offset, size, zero: chunk = u32 count + count chunk-relative offsets
  id 7  offset, size, zero

Wave system ("WSYS", AudioWaveSys_Parse 0x801A2300):
  0x00 "WSYS"  0x04 u32 size  0x08 u32 id  0x0C u32 (0)
  0x10 u32 -> WINF            0x14 u32 -> WBCT
  WINF: 0x00 "WINF", 0x04 u32 group count, 0x08 u32 -> group, ...
  group (one .aw file):
    0x00 char[] file name inside AudioRes/Banks/, zero padded
    0x40..0x6F zero in the file (memory block and load state at run time)
    0x70 u32 wave count, 0x74 u32 -> wave info, ...
  wave info, 0x2C bytes:
    0x00 u8  (0)             0x01 u8  format (0..7, see aw.py)
    0x02 u8  root key        0x03 u8  (0)
    0x04 f32 sample rate     0x08 u32 offset in the .aw file
    0x0C u32 size in bytes   0x10 u32 loop flag (0 or 0xFFFFFFFF)
    0x14 u32 loop start sample   0x18 u32 loop end sample
    0x1C u32 sample count
    0x20 s16 last decoded sample before the loop start
    0x22 s16 second to last decoded sample before the loop start
    0x24 u32 (0; pointer to the group's load state at run time)
    0x28 u16, u16 (14, 14 in every wave; no reader found)
  WBCT: 0x00 "WBCT", 0x04 u32 (-1; current scene at run time),
        0x08 u32 scene count, 0x0C u32 -> SCNE, ...
  SCNE: 0x00 "SCNE", 0x04 u32 link flag, 0x08 u32 dependency count,
        0x0C u32 -> C-DF, 0x10 u32 -> C-EX, 0x14 u32 -> C-ST,
        0x18 u32 dependency group index, ...
  C-DF / C-EX / C-ST: tag, 0x04 u32 count, 0x08 u32 -> entry, ...
  entry, 0x38 bytes: 0x00 u16 scene index (used for linked C-EX entries),
        0x02 u16 wave id, rest zero / -1 (filled at run time)
  Scene g describes group g: C-DF entry i belongs to wave info i of the
  group (AudioWaveSys_AssignGroupWaves 0x801A2780).

Instrument bank ("IBNK", AudioBank_Relocate 0x801A1F00):
  0x00 "IBNK"  0x04 u32 size  0x08 u32 id  0x0C..0x1F zero
  0x20 "BANK"
  0x24  u32 -> INST * 128     programs 0..127
  0x224 u32 * 100             programs 128..227 (all zero in this game)
  0x3B4 u32 -> PER2 * 12      programs 228..239 (percussion sets)
  INST: 0x00 "INST", 0x04 u32 flags, 0x08 f32 volume, 0x0C f32 pitch,
        0x10 u32 -> oscillator * 2, 0x18 u32 -> random effect * 2,
        0x20 u32 -> sense effect * 2, 0x28 u32 key region count,
        0x2C u32 -> key region, ...
  key region: 0x00 u8 highest key, 0x04 u32 count, 0x08 u32 -> velocity region
  velocity region, 0x10 bytes: 0x00 u8 highest velocity,
        0x04 u16 wave system id (0xFFFF = same index as the bank),
        0x06 u16 wave id, 0x08 f32 volume, 0x0C f32 pitch
  PER2: 0x00 "PER2", 0x88 u32 -> key entry * 128, 0x288 s8 pan * 128,
        0x308 u16 release * 128
  key entry: 0x00 f32 volume, 0x04 f32 pitch, 0x08 u32 -> random effect * 2,
        0x10 u32 velocity region count, 0x14 u32 -> velocity region, ...
  oscillator, 0x18 bytes: 0x00 u8 target, 0x04 f32 rate,
        0x08 u32 -> attack table, 0x0C u32 -> release table,
        0x10 f32 scale, 0x14 f32 offset
        table rows are s16 {mode, time, value}; mode 13 = jump to row
        `value`, 14 = hold, 15 = stop, else curve type 0..2
  random effect: 0x00 u8 target, 0x04 f32 base, 0x08 f32 range
  sense effect:  0x00 u8 target, 0x01 u8 source (1 velocity, 2 key),
        0x02 u8 centre, 0x04 f32 low value, 0x08 f32 high value
  targets: 0 volume, 1 pitch, 2..4 three further channel parameters

Usage:
  aaf.py JaiInit.aaf           summary
  aaf.py JaiInit.aaf --json    everything as JSON on stdout
"""

import json
import struct
import sys
from pathlib import Path
from typing import Dict, List, Optional

COMMAND_NAMES = {0: "end", 1: "sound_table", 2: "instrument_banks", 3: "wave_systems",
                 4: "sequence_archives", 5: "stream_files", 6: "table6", 7: "table7"}
WAVE_INFO_SIZE = 0x2C
MAX_ENV_ROWS = 256


def _u8(d: bytes, o: int) -> int:
    return d[o]


def _u16(d: bytes, o: int) -> int:
    return struct.unpack_from(">H", d, o)[0]


def _s16(d: bytes, o: int) -> int:
    return struct.unpack_from(">h", d, o)[0]


def _u32(d: bytes, o: int) -> int:
    return struct.unpack_from(">I", d, o)[0]


def _f32(d: bytes, o: int) -> float:
    return struct.unpack_from(">f", d, o)[0]


def _cstr(d: bytes, o: int, limit: int) -> str:
    raw = d[o:o + limit]
    return raw.split(b"\0", 1)[0].decode("ascii", "replace")


def parse_commands(data: bytes) -> List[dict]:
    """Walk the command list the way AudioSys_LoadInitAaf does.

    Returns one dict per command with its word index, id, name and
    arguments. Lists (ids 2..5) carry an "entries" list.
    """
    cmds: List[dict] = []
    i = 0
    nwords = len(data) // 4
    while i < nwords:
        cid = _u32(data, i * 4)
        cmd = {"word": i, "id": cid, "name": COMMAND_NAMES.get(cid, "unknown")}
        i += 1
        if cid == 0:
            cmds.append(cmd)
            break
        if cid == 1:
            if _u32(data, (i + 2) * 4):
                cmd["long_form"] = True
                cmd["words"] = [_u32(data, (i + k) * 4) for k in range(6)]
                i += 6
            else:
                cmd["long_form"] = False
                cmd["offset"], cmd["size"] = _u32(data, i * 4), _u32(data, (i + 1) * 4)
                i += 3
        elif cid in (2, 3):
            entries = []
            while _u32(data, i * 4):
                entries.append({"offset": _u32(data, i * 4), "size": _u32(data, (i + 1) * 4),
                                "flag": _u32(data, (i + 2) * 4)})
                i += 3
            i += 1
            cmd["entries"] = entries
        elif cid in (4, 5):
            entries = []
            while _u32(data, i * 4):
                entries.append({"offset": _u32(data, i * 4), "size": _u32(data, (i + 1) * 4)})
                i += 2
            i += 1
            cmd["entries"] = entries
        elif cid in (6, 7):
            cmd["offset"], cmd["size"] = _u32(data, i * 4), _u32(data, (i + 1) * 4)
            i += 3
        else:
            # Unknown ids: the loader skips words up to and including a zero.
            while i < nwords and _u32(data, i * 4):
                i += 1
            i += 1
        cmds.append(cmd)
    return cmds


def parse_wave_info(data: bytes, o: int) -> dict:
    """Decode one 0x2C-byte wave info record at absolute offset o."""
    return {
        "info_offset": o,
        "unk00": _u8(data, o),
        "format": _u8(data, o + 1),
        "root_key": _u8(data, o + 2),
        "unk03": _u8(data, o + 3),
        "sample_rate": _f32(data, o + 4),
        "offset": _u32(data, o + 8),
        "size": _u32(data, o + 0xC),
        "loop_flag": _u32(data, o + 0x10),
        "loop": (_u32(data, o + 0x10) & 0xFFFF) != 0,
        "loop_start": _u32(data, o + 0x14),
        "loop_end": _u32(data, o + 0x18),
        "sample_count": _u32(data, o + 0x1C),
        "loop_hist1": _s16(data, o + 0x20),
        "loop_hist2": _s16(data, o + 0x22),
        "runtime24": _u32(data, o + 0x24),
        "unk28": _u16(data, o + 0x28),
        "unk2a": _u16(data, o + 0x2A),
    }


def _parse_scene_list(data: bytes, base: int, rel: int, tag: bytes) -> Optional[List[dict]]:
    if rel == 0:
        return None
    o = base + rel
    if data[o:o + 4] != tag:
        return None
    out = []
    for i in range(_u32(data, o + 4)):
        e = base + _u32(data, o + 8 + 4 * i)
        out.append({"entry_offset": e, "scene": _u16(data, e), "wave_id": _u16(data, e + 2)})
    return out


def parse_wsys(data: bytes, base: int) -> dict:
    """Parse a WSYS chunk at absolute offset base.

    Each wave gets "wave_id" from the scene that describes its group, or
    None when no scene entry covers it.
    """
    if data[base:base + 4] != b"WSYS":
        raise ValueError(f"no WSYS at 0x{base:X}")
    winf = base + _u32(data, base + 0x10)
    wbct = base + _u32(data, base + 0x14)
    if data[winf:winf + 4] != b"WINF" or data[wbct:wbct + 4] != b"WBCT":
        raise ValueError(f"WSYS at 0x{base:X}: WINF/WBCT tag missing")
    ws = {"offset": base, "size": _u32(data, base + 4), "id": _u32(data, base + 8),
          "unk0c": _u32(data, base + 0xC), "winf_offset": winf, "wbct_offset": wbct,
          "wbct_word4": _u32(data, wbct + 4), "groups": [], "scenes": []}
    for g in range(_u32(data, winf + 4)):
        go = base + _u32(data, winf + 8 + 4 * g)
        waves = [parse_wave_info(data, base + _u32(data, go + 0x74 + 4 * w))
                 for w in range(_u32(data, go + 0x70))]
        for w in waves:
            w["wave_id"] = None
        ws["groups"].append({"offset": go, "name": _cstr(data, go, 0x40),
                             "runtime_area_zero": not any(data[go + 0x40:go + 0x70]),
                             "waves": waves})
    for s in range(_u32(data, wbct + 8)):
        so = base + _u32(data, wbct + 0xC + 4 * s)
        if data[so:so + 4] != b"SCNE":
            raise ValueError(f"no SCNE at 0x{so:X}")
        ndep = _u32(data, so + 8)
        scene = {"offset": so, "link_flag": _u32(data, so + 4),
                 "dependencies": [_u32(data, so + 0x18 + 4 * i) for i in range(ndep)],
                 "cdf": _parse_scene_list(data, base, _u32(data, so + 0xC), b"C-DF"),
                 "cex": _parse_scene_list(data, base, _u32(data, so + 0x10), b"C-EX"),
                 "cst": _parse_scene_list(data, base, _u32(data, so + 0x14), b"C-ST")}
        ws["scenes"].append(scene)
        if s < len(ws["groups"]):
            waves = ws["groups"][s]["waves"]
            ids = list(scene["cdf"] or [])
            if not scene["link_flag"]:
                ids += list(scene["cex"] or [])
            for w, e in zip(waves, ids):
                w["wave_id"] = e["wave_id"]
    return ws


def _parse_env(data: bytes, o: int, end: int) -> List[List[int]]:
    rows = []
    while o + 6 <= end and len(rows) < MAX_ENV_ROWS:
        row = [_s16(data, o), _s16(data, o + 2), _s16(data, o + 4)]
        rows.append(row)
        if row[0] in (13, 14, 15):
            break
        o += 6
    return rows


def _parse_osc(data: bytes, base: int, rel: int, end: int) -> Optional[dict]:
    if rel == 0:
        return None
    o = base + rel
    att, rel_ = _u32(data, o + 8), _u32(data, o + 0xC)
    return {"offset": o, "target": _u8(data, o), "rate": _f32(data, o + 4),
            "attack_offset": att, "release_offset": rel_,
            "attack": _parse_env(data, base + att, end) if att else None,
            "release": _parse_env(data, base + rel_, end) if rel_ else None,
            "scale": _f32(data, o + 0x10), "bias": _f32(data, o + 0x14)}


def _parse_rand(data: bytes, base: int, rel: int) -> Optional[dict]:
    if rel == 0:
        return None
    o = base + rel
    return {"offset": o, "target": _u8(data, o), "base": _f32(data, o + 4), "range": _f32(data, o + 8)}


def _parse_sense(data: bytes, base: int, rel: int) -> Optional[dict]:
    if rel == 0:
        return None
    o = base + rel
    return {"offset": o, "target": _u8(data, o), "source": _u8(data, o + 1), "centre": _u8(data, o + 2),
            "low": _f32(data, o + 4), "high": _f32(data, o + 8)}


def _parse_vel(data: bytes, o: int) -> dict:
    return {"offset": o, "max_velocity": _u8(data, o), "wave_system": _u16(data, o + 4),
            "wave_id": _u16(data, o + 6), "volume": _f32(data, o + 8), "pitch": _f32(data, o + 0xC)}


def parse_inst(data: bytes, base: int, rel: int, end: int) -> dict:
    """Parse one INST record (base = IBNK offset, rel = offset inside it)."""
    o = base + rel
    inst = {"offset": o, "tag": data[o:o + 4].decode("ascii", "replace"),
            "flags": _u32(data, o + 4), "volume": _f32(data, o + 8), "pitch": _f32(data, o + 0xC),
            "oscillators": [_parse_osc(data, base, _u32(data, o + 0x10 + 4 * i), end) for i in range(2)],
            "random_effects": [_parse_rand(data, base, _u32(data, o + 0x18 + 4 * i)) for i in range(2)],
            "sense_effects": [_parse_sense(data, base, _u32(data, o + 0x20 + 4 * i)) for i in range(2)],
            "key_regions": []}
    for k in range(_u32(data, o + 0x28)):
        ko = base + _u32(data, o + 0x2C + 4 * k)
        vels = [_parse_vel(data, base + _u32(data, ko + 8 + 4 * v)) for v in range(_u32(data, ko + 4))]
        inst["key_regions"].append({"offset": ko, "max_key": _u8(data, ko), "velocity_regions": vels})
    return inst


def parse_perc(data: bytes, base: int, rel: int) -> dict:
    """Parse one percussion set (PER2)."""
    o = base + rel
    tag = data[o:o + 4]
    perc = {"offset": o, "tag": tag.decode("ascii", "replace"), "keys": {}}
    for key in range(128):
        krel = _u32(data, o + 0x88 + 4 * key)
        if not krel:
            continue
        ko = base + krel
        vels = [_parse_vel(data, base + _u32(data, ko + 0x14 + 4 * v)) for v in range(_u32(data, ko + 0x10))]
        entry = {"offset": ko, "volume": _f32(data, ko), "pitch": _f32(data, ko + 4),
                 "random_effects": [_parse_rand(data, base, _u32(data, ko + 8 + 4 * i)) for i in range(2)],
                 "velocity_regions": vels}
        if tag == b"PER2":
            entry["pan"] = struct.unpack_from(">b", data, o + 0x288 + key)[0]
            entry["release"] = _u16(data, o + 0x308 + 2 * key)
        perc["keys"][key] = entry
    return perc


def parse_ibnk(data: bytes, base: int, size: Optional[int] = None) -> dict:
    """Parse an IBNK chunk at absolute offset base."""
    if data[base:base + 4] != b"IBNK" or data[base + 0x20:base + 0x24] != b"BANK":
        raise ValueError(f"no IBNK/BANK at 0x{base:X}")
    end = base + (size if size is not None else _u32(data, base + 4))
    b = base + 0x20
    bank = {"offset": base, "size": _u32(data, base + 4), "id": _u32(data, base + 8),
            "instruments": {}, "programs_128_227": {}, "percussion": {}}
    for i in range(128):
        rel = _u32(data, b + 4 + 4 * i)
        if rel:
            bank["instruments"][i] = parse_inst(data, base, rel, end)
    for i in range(100):
        rel = _u32(data, b + 0x204 + 4 * i)
        if rel:
            bank["programs_128_227"][128 + i] = {"offset": base + rel}
    for i in range(12):
        rel = _u32(data, b + 0x394 + 4 * i)
        if rel:
            bank["percussion"][228 + i] = parse_perc(data, base, rel)
    return bank


def parse_barc(data: bytes, base: int, size: int) -> dict:
    """Sequence archive index. Layout taken from the data only (not traced in code):
    "BARC", "----", u32 0, u32 count, char[16] archive name, then 0x20-byte
    entries {char[14] name, u16, u32, u32, u32 offset, u32 size}."""
    out = {"offset": base, "tag": data[base:base + 8].decode("ascii", "replace"),
           "count": _u32(data, base + 0xC), "archive": _cstr(data, base + 0x10, 0x10), "entries": []}
    for i in range(out["count"]):
        e = base + 0x20 + 0x20 * i
        if e + 0x20 > base + size:
            break
        out["entries"].append({"name": _cstr(data, e, 0xE), "word0e": _u16(data, e + 0xE),
                               "word10": _u32(data, e + 0x10), "word14": _u32(data, e + 0x14),
                               "offset": _u32(data, e + 0x18), "size": _u32(data, e + 0x1C)})
    return out


def parse_stream_table(data: bytes, base: int, size: int) -> dict:
    """Stream file table. Layout taken from the data only: u32 count, 12 zero
    bytes, then 0x30-byte entries {char[16] name, 0x20 bytes that repeat the
    first words of the .afc header}."""
    out = {"offset": base, "count": _u32(data, base), "entries": []}
    for i in range(out["count"]):
        e = base + 0x10 + 0x30 * i
        if e + 0x30 > base + size:
            break
        out["entries"].append({"name": _cstr(data, e, 0x10), "data_size": _u32(data, e + 0x10),
                               "samples": _u32(data, e + 0x14), "rate": _u16(data, e + 0x18),
                               "format": _u16(data, e + 0x1A)})
    return out


def parse_aaf(data: bytes) -> dict:
    """Parse a whole .aaf file.

    Returns {"commands", "wave_systems", "banks", "sequence_archives",
    "stream_tables"}. Wave systems and banks carry "index" (their position in
    the command list, which is the run-time table index), "load_flag"/"flag"
    and the parsed chunk.
    """
    cmds = parse_commands(data)
    out = {"commands": cmds, "wave_systems": [], "banks": [], "sequence_archives": [], "stream_tables": []}
    for cmd in cmds:
        if cmd["id"] == 3:
            for idx, e in enumerate(cmd["entries"]):
                ws = parse_wsys(data, e["offset"])
                ws.update(index=idx, list_size=e["size"], load_flag=e["flag"])
                out["wave_systems"].append(ws)
        elif cmd["id"] == 2:
            for idx, e in enumerate(cmd["entries"]):
                bank = parse_ibnk(data, e["offset"], e["size"])
                bank.update(index=idx, list_size=e["size"], flag=e["flag"])
                out["banks"].append(bank)
        elif cmd["id"] == 4:
            for e in cmd["entries"]:
                if data[e["offset"]:e["offset"] + 4] == b"BARC":
                    out["sequence_archives"].append(parse_barc(data, e["offset"], e["size"]))
        elif cmd["id"] == 5:
            for e in cmd["entries"]:
                out["stream_tables"].append(parse_stream_table(data, e["offset"], e["size"]))
    return out


def id_maps(aaf: dict) -> Dict[str, Dict[int, int]]:
    """Id -> table index maps, built like AudioWaveSys_SetIdMapping and
    AudioBank_SetIdMapping: ids below 256, first registration wins."""
    maps: Dict[str, Dict[int, int]] = {"wave_systems": {}, "banks": {}}
    for key in ("wave_systems", "banks"):
        for item in aaf[key]:
            if item["id"] < 0x100:
                maps[key].setdefault(item["id"], item["index"])
    return maps


def resolve_wave_system(aaf: dict, bank: dict, wave_system: int) -> Optional[int]:
    """Wave system table index for a velocity region of `bank`
    (AudioWaveSys_GetForWave 0x801A2680). None if nothing is registered."""
    if wave_system == 0xFFFF:
        idx: Optional[int] = bank["index"]
    else:
        idx = id_maps(aaf)["wave_systems"].get(wave_system)
    if idx is None or idx >= len(aaf["wave_systems"]):
        return None
    return idx


def bank_wave_refs(bank: dict) -> List[dict]:
    """Every velocity region of a bank as {program, key, wave_system, wave_id}."""
    refs = []
    for prog, inst in bank["instruments"].items():
        for kr in inst["key_regions"]:
            for v in kr["velocity_regions"]:
                refs.append({"program": prog, "key": kr["max_key"], "wave_system": v["wave_system"],
                             "wave_id": v["wave_id"]})
    for prog, perc in bank["percussion"].items():
        for key, entry in perc["keys"].items():
            for v in entry["velocity_regions"]:
                refs.append({"program": prog, "key": key, "wave_system": v["wave_system"],
                             "wave_id": v["wave_id"]})
    return refs


def summary(aaf: dict) -> str:
    lines = ["commands:"]
    for c in aaf["commands"]:
        if "entries" in c:
            lines.append(f"  word {c['word']:3d}  id {c['id']} {c['name']}: {len(c['entries'])} entries")
            for e in c["entries"]:
                flag = f" flag {e['flag']}" if "flag" in e else ""
                lines.append(f"            offset 0x{e['offset']:05X} size 0x{e['size']:05X}{flag}")
        elif "offset" in c:
            lines.append(f"  word {c['word']:3d}  id {c['id']} {c['name']}: offset 0x{c['offset']:05X} "
                         f"size 0x{c['size']:05X}")
        else:
            lines.append(f"  word {c['word']:3d}  id {c['id']} {c['name']}")
    lines.append("wave systems:")
    for ws in aaf["wave_systems"]:
        lines.append(f"  [{ws['index']}] id {ws['id']} at 0x{ws['offset']:05X} load_flag {ws['load_flag']}: "
                     f"{len(ws['groups'])} group(s), {len(ws['scenes'])} scene(s)")
        for g in ws["groups"]:
            waves = g["waves"]
            fmts = sorted({w["format"] for w in waves})
            loops = sum(1 for w in waves if w["loop"])
            end = max((w["offset"] + w["size"] for w in waves), default=0)
            ids = [w["wave_id"] for w in waves if w["wave_id"] is not None]
            idr = f"ids {min(ids)}..{max(ids)}" if ids else "no ids"
            lines.append(f"      {g['name']}: {len(waves)} waves, formats {fmts}, {loops} looped, "
                         f"{idr}, data end 0x{end:X}")
    lines.append("instrument banks:")
    for b in aaf["banks"]:
        refs = bank_wave_refs(b)
        targets = sorted({r["wave_system"] for r in refs})
        nperc = sum(len(p["keys"]) for p in b["percussion"].values())
        lines.append(f"  [{b['index']}] id {b['id']} at 0x{b['offset']:05X}: {len(b['instruments'])} instruments, "
                     f"{len(b['percussion'])} percussion sets ({nperc} keys), {len(refs)} wave references, "
                     f"wave system ids {targets}")
    for a in aaf["sequence_archives"]:
        lines.append(f"sequence archive {a['archive']}: {a['count']} entries")
    for t in aaf["stream_tables"]:
        lines.append("stream files: " + ", ".join(e["name"] for e in t["entries"]))
    return "\n".join(lines)


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 1
    aaf = parse_aaf(Path(args[0]).read_bytes())
    if "--json" in sys.argv[1:]:
        json.dump(aaf, sys.stdout, indent=1)
        sys.stdout.write("\n")
    else:
        print(summary(aaf))
    return 0


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
