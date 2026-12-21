#!/usr/bin/env python3
"""Wave banks (AudioRes/Banks/*.aw): sample data described by JaiInit.aaf.

An .aw file has no header. It is the sample data of every wave of one
wave-system group, one after the other, each wave padded to a multiple of
32 bytes. The game loads the whole file into audio RAM unchanged
(AudioBank_LoadWaveBank 0x801A3980) and addresses a wave as
`base + offset`; offset, size, sample rate, loop points and format come
from the wave info records in JaiInit.aaf (see aaf.py).

Wave format byte -> DSP channel block (AudioDspBlk_SetWaveSource
0x801A1860, byte tables at 0x804D7920 and 0x804D7928):

  format   block 0x64   block 0x100
  0        16           9      16 samples in 9 bytes: 4-bit ADPCM
  1        16           5      16 samples in 5 bytes (2-bit ADPCM)
  2        1            8      1 sample in 8 bits (PCM)
  3        1            16     1 sample in 16 bits (PCM)
  4..7     1/16/16/1    1      unknown (the loop fields are not copied)

Every wave of this game is format 0, so only that decoder exists here;
the reading of formats 1..3 rests on the two numbers alone.

Format 0 uses the frame of the .afc streams (afc.py): header byte (high
nibble shift, low nibble coefficient pair index) + 8 bytes of 4-bit
codes, high nibble first, 16 samples:

    sample = (NIBBLE[code] << shift) + ((c1 * hist1 + c2 * hist2) >> 11)

The samples are decoded by the DSP, not by PowerPC code. What the code
shows: the 16 coefficient pairs at 0x80390BE0, equal to the stream
decoder's table, are handed to the DSP with command 0x81
(AudioDsp_SendChannelTable 0x801A1CC0). The frame layout was confirmed on
the data (verify_group): the wave info of a looped wave stores the two
samples that precede the frame holding the loop start, and this decoder
reproduces both values exactly for all 197 looped waves.

Loops: loop_start and loop_end are sample indices; when the loop flag is
set the DSP block gets loop_end as its end position instead of the sample
count. Samples stored after loop_end are still written to the WAV file.
The bytes between waves are not always zero: they repeat what an earlier,
longer wave had at the same distance from its start (leftovers of the
buffer the bank was written from).

Usage:
  aw.py JaiInit.aaf BANKS_DIR OUT_DIR     write OUT_DIR/<aw name>/<wave id>.wav
                                          and OUT_DIR/waves.json
  aw.py JaiInit.aaf BANKS_DIR --check     decode and verify, write nothing
"""

import json
import sys
import wave
from array import array
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aaf as aaf_format  # noqa: E402

# format byte -> (name, value for DSP block 0x64, value for DSP block 0x100)
FORMATS = {0: ("adpcm4", 16, 9), 1: ("adpcm2", 16, 5), 2: ("pcm8", 1, 8), 3: ("pcm16", 1, 16),
           4: ("unknown", 1, 1), 5: ("unknown", 16, 1), 6: ("unknown", 16, 1), 7: ("unknown", 1, 1)}

ADPCM_COEFS = [
    (0, 0), (2048, 0), (0, 2048), (1024, 1024),
    (4096, -2048), (3584, -1536), (3072, -1024), (4608, -2560),
    (4200, -2248), (4800, -2300), (5120, -3072), (2048, -2048),
    (1024, -1024), (-1024, 1024), (-1024, 0), (-2048, 0),
]
ADPCM_NIBBLES = [0, 1, 2, 3, 4, 5, 6, 7, -8, -7, -6, -5, -4, -3, -2, -1]


class UnsupportedFormat(ValueError):
    pass


def adpcm4_decode(data: bytes, sample_count: Optional[int] = None,
                  hist: Tuple[int, int] = (0, 0)) -> array:
    """Decode mono 9-byte / 16-sample ADPCM frames to signed 16-bit samples.

    Trailing bytes that do not fill a frame are ignored. The result is cut
    to `sample_count` when given. Values outside the 16-bit range are
    clamped; no wave of this game produces one.
    """
    out = array("h")
    append = out.append
    h1, h2 = hist
    nib = ADPCM_NIBBLES
    for pos in range(0, len(data) - len(data) % 9, 9):
        head = data[pos]
        shift = head >> 4
        c1, c2 = ADPCM_COEFS[head & 0xF]
        for byte in data[pos + 1:pos + 9]:
            s = (nib[byte >> 4] << shift) + ((c1 * h1 + c2 * h2) >> 11)
            if s > 32767:
                s = 32767
            elif s < -32768:
                s = -32768
            append(s)
            h2 = h1
            h1 = s
            s = (nib[byte & 0xF] << shift) + ((c1 * h1 + c2 * h2) >> 11)
            if s > 32767:
                s = 32767
            elif s < -32768:
                s = -32768
            append(s)
            h2 = h1
            h1 = s
    if sample_count is not None:
        del out[sample_count:]
    return out


def decode_wave(aw: bytes, info: dict) -> array:
    """Decode one wave (an aaf.py wave info dict) from the bytes of its .aw file."""
    fmt = info["format"]
    if fmt != 0:
        name = FORMATS.get(fmt, ("unknown",))[0]
        raise UnsupportedFormat(f"wave format {fmt} ({name}) has no decoder: no such wave exists in this game")
    start, size = info["offset"], info["size"]
    if start + size > len(aw):
        raise ValueError(f"wave data 0x{start:X}+0x{size:X} runs past the end of the file (0x{len(aw):X})")
    return adpcm4_decode(aw[start:start + size], info["sample_count"])


def write_wav(path: Path, samples: array, rate: int) -> None:
    """Write mono signed 16-bit samples as a WAV file."""
    if sys.byteorder == "big":
        samples = array("h", samples)
        samples.byteswap()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


def iter_waves(aaf: dict) -> Iterable[Tuple[dict, dict, dict]]:
    """Yield (wave system, group, wave info) for every wave of a parsed .aaf."""
    for ws in aaf["wave_systems"]:
        for group in ws["groups"]:
            for info in group["waves"]:
                yield ws, group, info


def find_group(aaf: dict, aw_name: str) -> Optional[Tuple[dict, dict]]:
    """(wave system, group) whose file name is aw_name, ignoring case; None if absent."""
    for ws in aaf["wave_systems"]:
        for group in ws["groups"]:
            if group["name"].lower() == aw_name.lower():
                return ws, group
    return None


def wave_name(info: dict, index: int) -> str:
    """File stem for a wave: its wave id, or `x<index>` when no scene names it."""
    return f"{info['wave_id']:04d}" if info["wave_id"] is not None else f"x{index:04d}"


def coverage(group: dict, file_size: int) -> dict:
    """Compare the wave ranges of a group with the size of its .aw file.

    Returns {"wave_bytes", "padding_bytes", "gaps", "overlaps", "uncovered"}.
    `gaps` lists the (start, end) byte ranges between waves and after the
    last one; `uncovered` lists the gaps that are longer than padding to
    the next multiple of 32 would be.
    """
    spans = sorted((w["offset"], w["offset"] + w["size"]) for w in group["waves"])
    gaps: List[Tuple[int, int]] = []
    overlaps: List[Tuple[int, int]] = []
    pos = 0
    for start, end in spans:
        if start > pos:
            gaps.append((pos, start))
        elif start < pos:
            overlaps.append((start, min(pos, end)))
        pos = max(pos, end)
    if pos < file_size:
        gaps.append((pos, file_size))
    return {"wave_bytes": sum(e - s for s, e in spans), "padding_bytes": sum(e - s for s, e in gaps),
            "gaps": gaps, "overlaps": overlaps,
            "uncovered": [(s, e) for s, e in gaps if e != min(file_size, (s + 31) & ~31)]}


def verify_group(group: dict, data: bytes) -> dict:
    """Self-checks of the format reading against one .aw file.

    loop_history: looped waves whose stored history words equal the two
      decoded samples before the frame that holds loop_start.
    padding_stale: gaps that equal the bytes an earlier wave left at the
      same position of one reused buffer (zero where nothing was written).
    Also counts sizes that are whole frames and sample counts that end in
    the last frame.
    """
    res = {"waves": len(group["waves"]), "whole_frames": 0, "count_in_last_frame": 0, "looped": 0,
           "loop_history": 0, "loop_frame_aligned": 0, "gaps": 0, "padding_zero": 0, "padding_stale": 0,
           "samples_after_loop_end": 0}
    buf = bytearray()
    waves = group["waves"]
    for i, info in enumerate(waves):
        raw = data[info["offset"]:info["offset"] + info["size"]]
        frames = len(raw) // 9
        res["whole_frames"] += len(raw) % 9 == 0
        res["count_in_last_frame"] += (frames - 1) * 16 < info["sample_count"] <= frames * 16
        if info["loop"] and info["format"] == 0:
            res["looped"] += 1
            first = info["loop_start"] & ~15
            res["loop_frame_aligned"] += first == info["loop_start"]
            x = adpcm4_decode(raw[:first // 16 * 9])
            want = (x[first - 1], x[first - 2]) if first >= 2 else (0, 0)
            res["loop_history"] += want == (info["loop_hist1"], info["loop_hist2"])
            res["samples_after_loop_end"] += max(0, info["sample_count"] - info["loop_end"])
        end = info["offset"] + info["size"]
        nxt = min((w["offset"] for w in waves if w["offset"] >= end), default=len(data))
        gap = data[end:nxt]
        buf[:len(raw)] = raw
        if len(buf) < len(raw) + len(gap):
            buf.extend(bytes(len(raw) + len(gap) - len(buf)))
        if gap:
            res["gaps"] += 1
            res["padding_zero"] += not any(gap)
            res["padding_stale"] += gap == bytes(buf[len(raw):len(raw) + len(gap)])
    return res


def referenced_waves(aaf: dict) -> Dict[Tuple[int, int], List[dict]]:
    """Map (wave system index, wave id) -> instrument references to it.

    Uses every key/velocity region of every instrument and percussion set;
    the wave system is resolved as AudioWaveSys_GetForWave does.
    """
    refs: Dict[Tuple[int, int], List[dict]] = {}
    for bank in aaf["banks"]:
        for r in aaf_format.bank_wave_refs(bank):
            idx = aaf_format.resolve_wave_system(aaf, bank, r["wave_system"])
            if idx is None:
                continue
            refs.setdefault((idx, r["wave_id"]), []).append(
                {"bank": bank["index"], "bank_id": bank["id"], "program": r["program"], "key": r["key"]})
    return refs


def wave_entry(ws: dict, group: dict, info: dict, index: int, refs: List[dict]) -> dict:
    """The waves.json record for one wave. `used_by` lists `bank id:program`."""
    return {
        "file": f"{Path(group['name']).stem}/{wave_name(info, index)}.wav",
        "aw": group["name"], "wave_system": ws["index"], "wave_system_id": ws["id"],
        "index": index, "wave_id": info["wave_id"], "format": info["format"],
        "root_key": info["root_key"], "sample_rate": info["sample_rate"],
        "offset": info["offset"], "size": info["size"], "samples": info["sample_count"],
        "loop": info["loop"], "loop_start": info["loop_start"] if info["loop"] else None,
        "loop_end": info["loop_end"] if info["loop"] else None,
        "used_by": sorted({f"{r['bank_id']}:{r['program']}" for r in refs}),
    }


def extract_group(aaf: dict, ws: dict, group: dict, data: bytes, out_dir: Optional[Path],
                  refs: Optional[Dict[Tuple[int, int], List[dict]]] = None) -> dict:
    """Decode every wave of one group from the bytes of its .aw file.

    With out_dir, writes <out_dir>/<wave id>.wav. Returns
    {"bank": totals and coverage, "waves": [wave_entry, ...]}.
    """
    if refs is None:
        refs = referenced_waves(aaf)
    cov = coverage(group, len(data))
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    total = 0
    for i, info in enumerate(group["waves"]):
        samples = decode_wave(data, info)
        total += len(samples)
        entry = wave_entry(ws, group, info, i, refs.get((ws["index"], info["wave_id"]), []))
        if out_dir is not None:
            write_wav(out_dir / Path(entry["file"]).name, samples, int(round(info["sample_rate"])))
        entries.append(entry)
    bank = {"aw": group["name"], "wave_system": ws["index"], "wave_system_id": ws["id"],
            "file_size": len(data), "waves": len(entries), "samples": total,
            "wave_bytes": cov["wave_bytes"], "padding_bytes": cov["padding_bytes"],
            "uncovered": cov["uncovered"], "overlaps": cov["overlaps"]}
    return {"bank": bank, "waves": entries}


def extract(aaf: dict, banks_dir: Path, out_dir: Optional[Path]) -> dict:
    """Decode every wave of every group whose .aw file is in banks_dir.

    With out_dir, writes <out_dir>/<aw stem>/<wave id>.wav and
    <out_dir>/waves.json; with None only decodes. Returns the index that
    waves.json holds: {"banks": [per-file totals], "waves": [...]}.
    """
    refs = referenced_waves(aaf)
    index: dict = {"banks": [], "waves": []}
    for ws in aaf["wave_systems"]:
        for group in ws["groups"]:
            path = banks_dir / group["name"]
            if not path.is_file():
                index["banks"].append({"aw": group["name"], "missing": True})
                continue
            sub = None if out_dir is None else out_dir / path.stem
            res = extract_group(aaf, ws, group, path.read_bytes(), sub, refs)
            index["banks"].append(res["bank"])
            index["waves"] += res["waves"]
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "waves.json").write_text(json.dumps(index, indent=1) + "\n")
    return index


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv[1:]
    if len(args) != (2 if check else 3):
        print(__doc__)
        return 1
    aaf = aaf_format.parse_aaf(Path(args[0]).read_bytes())
    banks_dir = Path(args[1])
    index = extract(aaf, banks_dir, None if check else Path(args[2]))
    for b in index["banks"]:
        if b.get("missing"):
            print(f"{b['aw']}: file not found")
            continue
        print(f"{b['aw']}: {b['waves']} waves, {b['samples']} samples, {b['wave_bytes']} wave bytes + "
              f"{b['padding_bytes']} padding = {b['file_size']} file bytes, "
              f"{len(b['uncovered'])} unexplained ranges, {len(b['overlaps'])} overlaps")
        if check:
            _, group = find_group(aaf, b["aw"])
            v = verify_group(group, (banks_dir / group["name"]).read_bytes())
            print(f"    whole frames {v['whole_frames']}/{v['waves']}, sample count in last frame "
                  f"{v['count_in_last_frame']}/{v['waves']}, loop history {v['loop_history']}/{v['looped']} "
                  f"({v['loop_frame_aligned']} loops start on a frame), padding explained "
                  f"{v['padding_stale']}/{v['gaps']} ({v['padding_zero']} all zero), "
                  f"{v['samples_after_loop_end']} samples after loop ends")
    unused = sum(1 for w in index["waves"] if not w["used_by"])
    print(f"{len(index['waves'])} waves decoded, {unused} not referenced by any instrument")
    if not check:
        print(f"wrote {args[2]}/waves.json")
    return 0


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
