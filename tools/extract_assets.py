#!/usr/bin/env python3
"""Asset extractor: convert every file of a Luigi's Mansion disc into open formats.

Input is the `files/` folder of your own disc, extracted with Dolphin ("Extract
Entire Disc") or any other tool. No disc-image reader exists in tools/, so a raw
.iso/.gcm is not accepted; a folder that contains `files/` is (e.g. orig/GLME01).

Every file is classified by content (magic) and extension, decoded with the
modules in tools/formats/, and written below OUT_DIR at the same relative path:

  models    04B4 .mdl, J3D .bmd, room/scene .bin  -> OBJ + MTL + PNG textures
            .mp collision                         -> OBJ + MTL (floors, walls, ceilings)
  textures  .bti .tim, .bfn font sheets           -> PNG
  audio     .afc streams                          -> WAV
            .aw wave banks (with JaiInit.aaf)     -> one WAV per wave + waves.json
            .aaf audio init file                  -> JSON dump
            JaiArcS.arc sequences (with the .aaf) -> each sequence, approximate MIDI, sequences.json
  movie     .h4m                                  -> WAV (+ .y4m video with --video)
  text      event scripts, message CSVs, .lio, CVS files -> UTF-8 (from Shift-JIS);
            JMP tables -> JSON + TSV; .prm parameters -> TSV
  anims     .key .anm .tmb .clk .txp .sls .slk .bck .btk .bpk .brk -> JSON dumps
            .cmn .pth .lig .scd .sco cutscene files, .pcr particle effects -> JSON;
            .geb ghost glow, .clr colours, .pos gallery places -> JSON; .bas sounds of an animation -> TSV

Yay0 (.szp) and RARC (.arc, archive .mdl, gallery.bin) archives are unpacked
recursively: an archive becomes a directory of the same name holding its own
folder tree. Files without a decoder are copied as they are (--raw-unknown, on
by default), and so is any file whose decoder fails. manifest.json and
manifest.tsv in OUT_DIR list every input file, what it became and any error.
See docs/asset_extractor.md.

Usage:
  extract_assets.py DISC_FILES_DIR OUT_DIR [--only models,textures,audio,movie,text,anims,raw]
                    [--video] [--jobs N] [--limit N] [--no-raw-unknown]
"""

import argparse
import contextlib
import csv
import dataclasses
import io
import json
import math
import os
import sys
import time
import traceback
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent / "formats"))
import aaf  # noqa: E402
import afc  # noqa: E402
import aw  # noqa: E402
import bas  # noqa: E402
import bfn  # noqa: E402
import blo  # noqa: E402
import bti  # noqa: E402
import event_script  # noqa: E402
import gxtexture  # noqa: E402
import jaiseq  # noqa: E402
import jmp  # noqa: E402
import lmanim  # noqa: E402
import mdl  # noqa: E402
import misc  # noqa: E402
import mp  # noqa: E402
import pcr  # noqa: E402
import prm  # noqa: E402
import rarc  # noqa: E402
import room  # noqa: E402
import scene  # noqa: E402
import sls  # noqa: E402
import txp  # noqa: E402
import yay0  # noqa: E402

CATEGORIES = ("models", "textures", "audio", "movie", "text", "anims", "raw")
TEXT_EXTS = {".txt", ".csv", ".lio"}
LMANIM_EXTS = {".anm", ".tmb", ".clk"}


@dataclass
class Item:
    """One file to process: a disc file (data None) or an archive member (data set)."""
    out_rel: str              # output path relative to OUT_DIR (POSIX), archives as folders
    source: str               # disc path, members as `disc/path:member[:member]`
    disc_path: Optional[str] = None
    data: Optional[bytes] = None


@dataclass
class Opts:
    out: str
    only: Tuple[str, ...]
    video: bool
    raw: bool


# -- helpers --------------------------------------------------------------------

def safe_component(c: str) -> str:
    c = c.replace("\\", "_").replace("\0", "_").strip()
    return "_" if c in ("", ".", "..") else c


def safe_rel(path: str) -> str:
    return "/".join(safe_component(c) for c in path.split("/"))


def ext_of(name: str) -> str:
    return Path(name).suffix.lower()


def jsonable(obj):
    """Plain JSON types: dataclasses, tuples, bytes (hex) and non-finite floats (as strings)."""
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return {f.name: jsonable(getattr(obj, f.name)) for f in dataclasses.fields(obj)}
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, (bytes, bytearray)):
        return obj.hex()
    if isinstance(obj, float) and not math.isfinite(obj):
        return str(obj)
    return obj


def write_json(path: Path, obj) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(jsonable(obj), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def write_bytes(path: Path, data: bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def sjis_to_utf8(data: bytes) -> bytes:
    return data.decode("shift_jis", errors="replace").encode("utf-8")


# -- classification -------------------------------------------------------------

def classify(name: str, data: bytes) -> Tuple[str, Optional[str]]:
    """(category, kind) for already-decompressed data; kind None means no decoder."""
    ext = ext_of(name)
    parent = name.rsplit("/", 2)[-2] if name.count("/") else ""
    if data[:4] == b"RARC":
        return "archive", "rarc"
    if data[:2] == mdl.MAGIC:
        return "models", "mdl"
    if data[:8] in (b"J3D2bmd2", b"J3D2bmd3"):
        return "models", "bmd"
    if ext == ".bin" and room.is_room(data):
        return "models", "room"
    if data[:4] == b"J3D1":
        return "anims", "j3danim"
    if data[:5] == b"HVQM4":
        return "movie", "h4m"
    if ext in (".bti", ".tim"):
        return "textures", "bti"
    if ext == ".bfn":
        return "textures", "bfn"
    if ext == ".blo":
        return "text", "blo"
    if ext == ".afc":
        return "audio", "afc"
    if ext == ".aw":
        return "audio", "aw"
    if ext == ".aaf":
        return "audio", "aaf"
    if name.rsplit("/", 1)[-1].lower() == "jaiarcs.arc":  # no magic; indexed by the .aaf file
        return "audio", "jaiseq"
    if ext in TEXT_EXTS or parent == "CVS":
        return "text", "text"
    if not ext and jmp.is_jmp(data):
        return "text", "jmp"
    if ext == ".prm":
        return "text", "prm"
    if ext == ".mp":
        return "models", "mp"
    if ext == ".col":
        return "models", "col"
    if ext in (".geb", ".clr", ".pos"):
        return "anims", "misc"
    if ext == ".key":
        return "anims", "key"
    if ext in LMANIM_EXTS:
        return "anims", "lmanim"
    if ext == ".txp":
        return "anims", "txp"
    if ext in (".sls", ".slk"):
        return "anims", "sls"
    if ext == ".bas":
        return "anims", "bas"
    if ext == ".pcr":
        return "anims", "pcr"
    if ext in scene.ENDINGS:
        return "anims", "scene"
    return "raw", None


# -- converters: each returns the list of files written -------------------------

def check_mtl(mtl: Path) -> List[str]:
    """Texture references in an MTL that do not exist next to it."""
    missing = []
    for line in mtl.read_text().splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2 and parts[0] in ("map_Kd", "map_d") and not (mtl.parent / parts[1]).is_file():
            missing.append(parts[1])
    return missing


def model_dir(base: Path) -> Path:
    ext = base.suffix[1:].lower() or "model"
    return base.parent / f"{base.stem}_{ext}"


def conv_mdl(data: bytes, base: Path, ctx: dict) -> List[Path]:
    outdir = model_dir(base)
    m = mdl.Model(data, base.name)
    stem = Path(m.name).stem
    mdl.export_obj(m, outdir)
    # Textures no material references are written too (same names export_obj uses).
    alpha = {}
    for ti, t in enumerate(m.textures):
        rgba = m.texture_rgba(ti)
        if rgba is None:
            continue
        png = outdir / f"{stem}_tex{ti}.png"
        if not png.exists():
            gxtexture.write_png(png, rgba, t.width, t.height)
        alpha[png.name] = any(a < 255 for a in rgba[3::4])
    # export_obj gives no map_d; add it for textures with transparency, as j3d.py and room.py do.
    mtl = outdir / f"{stem}.mtl"
    lines = []
    for line in mtl.read_text().splitlines():
        lines.append(line)
        if line.startswith("map_Kd ") and alpha.get(line[7:]):
            lines.append("map_d " + line[7:])
    mtl.write_text("\n".join(lines) + "\n")
    ctx["missing"] = check_mtl(mtl)
    return sorted(outdir.iterdir())


def conv_bmd(data: bytes, base: Path, ctx: dict) -> List[Path]:
    import j3d  # needs numpy
    outdir = model_dir(base)
    m = j3d.J3DModel(data)
    j3d.export_obj(m, outdir, base.stem)
    ctx["missing"] = check_mtl(outdir / f"{base.stem}.mtl")
    return sorted(outdir.iterdir())


def conv_room(data: bytes, base: Path, ctx: dict) -> List[Path]:
    outdir = model_dir(base)
    r = room.Room(data)
    room.write_obj(r, outdir, base.stem)
    ctx["missing"] = check_mtl(outdir / f"{base.stem}.mtl")
    return sorted(outdir.iterdir())


def conv_mp(data: bytes, base: Path, ctx: dict) -> List[Path]:
    c = mp.Collision(data)
    ctx["note"] = f"{len(c.polygons)} collision polygons"
    return mp.write_obj(c, model_dir(base) / f"{base.stem}.obj")


def conv_col(data: bytes, base: Path, ctx: dict) -> List[Path]:
    out = base.with_name(base.name + ".obj")
    out.parent.mkdir(parents=True, exist_ok=True)
    misc.OldCollision(data).write_obj(out)
    return [out]


def conv_blo(data: bytes, base: Path, ctx: dict) -> List[Path]:
    s = blo.Layout(data)
    ctx["note"] = f"{s.width}x{s.height} screen, {sum(1 for _ in s.walk())} panes"
    return [write_json(base.with_name(base.name + ".json"), s.as_dict())]


def conv_bfn(data: bytes, base: Path, ctx: dict) -> List[Path]:
    font, out = bfn.Font(data), []
    base.parent.mkdir(parents=True, exist_ok=True)
    for i, s in enumerate(font.sheets):
        for n in range(s.count):
            out.append(base.with_name(f"{base.stem}_{i}_{n}.png"))
            gxtexture.write_png(out[-1], s.rgba(n), s.width, s.height)
    return out


def conv_bti(data: bytes, base: Path, ctx: dict) -> List[Path]:
    h, rgba, w, ht = bti.decode(data)
    out = base.with_suffix(".png")
    out.parent.mkdir(parents=True, exist_ok=True)
    gxtexture.write_png(out, rgba, w, ht)
    ctx["note"] = f"{gxtexture.FORMAT_NAMES.get(h.format, h.format)} {w}x{ht}"
    return [out]


def conv_afc(data: bytes, base: Path, ctx: dict) -> List[Path]:
    h = afc.parse_header(data)
    chans = afc.afc_decode(data[0x20:0x20 + h["data_size"]], 2)
    for c in chans:
        del c[h["samples"]:]
    out = base.with_suffix(".wav")
    out.parent.mkdir(parents=True, exist_ok=True)
    afc.write_wav(out, chans, h["rate"])
    ctx["note"] = f"{h['rate']} Hz, {len(chans[0]) / h['rate']:.1f} s"
    return [out]


def find_aaf(aw_path: Path) -> Tuple[dict, dict, dict]:
    """(parsed .aaf, wave system, group) for a wave bank on disc.

    The game builds the bank path as `Banks/` + the group's file name below the
    audio folder, so the init file is looked for one level above the .aw file
    (and next to it as a fallback).
    """
    tried = []
    for folder in (aw_path.parent.parent, aw_path.parent):
        for cand in sorted(folder.glob("*.aaf")):
            tried.append(cand.name)
            parsed = aaf.parse_aaf(cand.read_bytes())
            hit = aw.find_group(parsed, aw_path.name)
            if hit:
                return parsed, hit[0], hit[1]
    raise ValueError(f"no .aaf file describes {aw_path.name} (looked at: {', '.join(tried) or 'none found'})")


def conv_aw(data: bytes, base: Path, ctx: dict) -> List[Path]:
    item = ctx["item"]
    if item.disc_path is None:
        raise ValueError("a wave bank inside an archive has no init file next to it")
    parsed, ws, group = find_aaf(Path(item.disc_path))
    out_dir = base.with_suffix("")
    res = aw.extract_group(parsed, ws, group, data, out_dir)
    index = write_json(out_dir / "waves.json", res)
    bank = res["bank"]
    seconds = sum(w["samples"] / w["sample_rate"] for w in res["waves"])
    loops = sum(1 for w in res["waves"] if w["loop"])
    ctx["note"] = (f"{bank['waves']} waves ({loops} looped), {seconds:.0f} s, wave system {bank['wave_system_id']}; "
                   f"WAV files are next to waves.json")
    return [index]


def conv_aaf(data: bytes, base: Path, ctx: dict) -> List[Path]:
    parsed = aaf.parse_aaf(data)
    nwaves = sum(len(g["waves"]) for ws in parsed["wave_systems"] for g in ws["groups"])
    ninst = sum(len(b["instruments"]) for b in parsed["banks"])
    ctx["note"] = (f"{len(parsed['wave_systems'])} wave systems, {nwaves} waves, {len(parsed['banks'])} instrument "
                   f"banks, {ninst} instruments")
    return [write_json(base.with_name(base.name + ".json"), parsed)]


def conv_jaiseq(data: bytes, base: Path, ctx: dict) -> List[Path]:
    """Sequence archive -> every sequence as stored, plus an approximate MIDI file for each piece of music."""
    item = ctx["item"]
    if item.disc_path is None:
        raise ValueError("a sequence archive inside an archive has no init file next to it")
    inits = sorted(Path(item.disc_path).parent.parent.glob("*.aaf"))
    if not inits:
        raise ValueError("no .aaf file with the archive's index")
    _, arc, barc, _ = jaiseq.load(str(inits[0]), str(item.disc_path))
    out_dir = base.with_suffix("")
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, notes = [], 0
    for e in jaiseq.distinct_entries(barc):
        stem = f"{e['index']:02d}_{e['name'].rstrip('.')}"
        body = jaiseq.entry_data(barc, arc, e["index"])
        write_bytes(out_dir / stem, body)
        sim = jaiseq.Simulation(body).run()
        count = sim.note_count  # none in the sound-effect sequence, which only waits for the game
        info = jaiseq.write_midi(sim, str(out_dir / (stem + ".mid"))) if count else None
        notes += count
        rows.append({"index": e["index"], "name": e["name"], "size": e["size"], "notes": count,
                     "seconds": round(jaiseq.simulated_seconds(sim), 2) if count else None, "midi": stem + ".mid" if info else None})
    ctx["note"] = f"{len(rows)} sequences, {notes} notes; MIDI files are an approximation (docs/format_audio_seq.md)"
    return [write_json(out_dir / "sequences.json", rows)]


def conv_h4m(data: bytes, base: Path, ctx: dict) -> List[Path]:
    import h4m
    m = h4m.H4M(data)
    out = []
    base.parent.mkdir(parents=True, exist_ok=True)
    if m.header.audio_format == 4:
        chans = afc.afc_decode(m.audio_stream(), 2)
        wav = base.with_suffix(".wav")
        afc.write_wav(wav, chans, m.header.sample_rate)
        out.append(wav)
    else:
        ctx["note"] = f"audio format {m.header.audio_format} not supported"
    if ctx["opts"].video:
        y4m = base.with_suffix(".y4m")
        args = SimpleNamespace(cmd="video", out=y4m, start=0, count=None)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            h4m.cmd_video(m, args)
        out.append(y4m)
    else:
        ctx["note"] = "video skipped (use --video)"
    return out


def conv_text(data: bytes, base: Path, ctx: dict) -> List[Path]:
    out = [write_bytes(base, sjis_to_utf8(data))]
    if ext_of(base.name) == ".txt" and base.parent.name == "text":
        # An event script (Event/eventNN.szp: text/*.txt): also list the commands the interpreter sees.
        cmds = event_script.parse(data)
        listing = "".join(f"{c.line:5d}:  {event_script.fmt(c)}\n" for c in cmds)
        out.append(write_bytes(base.with_name(base.stem + ".commands.txt"), listing.encode("utf-8")))
    return out


_JMP_NAMES: Optional[Dict[int, str]] = None


def conv_jmp(data: bytes, base: Path, ctx: dict) -> List[Path]:
    global _JMP_NAMES
    if _JMP_NAMES is None:
        _JMP_NAMES = jmp.load_names()
    fields, rows = jmp.parse(data, _JMP_NAMES)
    kinds = {0: "int", 1: "string", 2: "float"}
    meta = [{"name": f.name, "hash": f"0x{f.hash:07X}", "type": kinds.get(f.type, f.type),
             "offset": f.offset, "mask": f"0x{f.mask:08X}", "shift": f.shift} for f in fields]
    js = write_json(base.with_name(base.name + ".json"), {"fields": meta, "rows": rows})
    tsv = base.with_name(base.name + ".tsv")
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow([f.name for f in fields])
    for r in rows:
        w.writerow([r[f.name] for f in fields])
    tsv.write_text(buf.getvalue(), encoding="utf-8")
    ctx["note"] = f"{len(rows)} rows, {len(fields)} fields"
    return [js, tsv]


def conv_prm(data: bytes, base: Path, ctx: dict) -> List[Path]:
    entries = prm.parse(data)
    ctx["note"] = f"{len(entries)} parameters"
    text = "".join(f"{e.name}\t{e.value}\n" for e in entries)
    return [write_bytes(base.with_name(base.name + ".tsv"), text.encode("utf-8"))]


def conv_bas(data: bytes, base: Path, ctx: dict) -> List[Path]:
    keys, old = bas.parse(data)
    ctx["note"] = f"{len(keys)} sounds" + (", old layout" if old else "")
    text = "".join("\t".join(row) + "\n" for row in bas.table(keys))
    return [write_bytes(base.with_name(base.name + ".tsv"), text.encode("utf-8"))]


def dump_scene(data: bytes, name: str) -> dict:
    return scene.to_json(scene.parse(name, data))


def dump_misc(data: bytes, name: str) -> dict:
    return misc.KINDS[name.lower().rsplit(".", 1)[-1]](data).as_dict()


def dump_pcr(data: bytes, name: str) -> dict:
    return pcr.parse(data)


def dump_key(data: bytes, name: str) -> dict:
    k = mdl.KeyAnim(data, name)
    joints = []
    for j in range(k.joint_count):
        chans = {}
        for c, cname in enumerate(mdl.KEY_TRACK_NAMES):
            tr = k.tracks[j][c]
            if tr.count == 0:
                continue
            if tr.count == 1:
                chans[cname] = {"constant": k.value(j, c, 0.0)}
            else:
                chans[cname] = {"keys": k.keys(j, c), "separate_tangents": tr.wide}
        joints.append(chans)
    return {"format": "key (04B4 joint animation)", "joint_count": k.joint_count, "frames": k.length,
            "flags": k.flags, "loops": k.loops,
            "units": "rotation keys/constants in raw units (key values x 360/4096 deg; constants are s16 angles)",
            "check": k.check(), "joints": joints}


def dump_lmanim(data: bytes, name: str) -> dict:
    obj = lmanim.parse(name, data)
    return {"format": lmanim.kind_of(name), "frames": getattr(obj, "frames", None),
            "info": lmanim.info(obj, full=True).splitlines(), "curves_per_frame": lmanim.sample(obj)}


def dump_txp(data: bytes, name: str) -> dict:
    t = txp.Txp(data, name)
    return {"format": "txp", "layout": t.layout, "wrap": t.wrap, "frames": t.frames,
            "entries": [{"material": m, "layer": la, "samplers": v, **x} for m, la, v, x in t.entries],
            "info": txp.describe(t, full=True).splitlines()}


def dump_sls(data: bytes, name: str) -> dict:
    if name.lower().endswith(".sls"):
        s = sls.Sls(data, name)
        return {"format": "sls (morph shapes)",
                "groups": [{"vertices": v, "shapes": sh} for v, sh in zip(s.group_vertices(), s.group_shapes())],
                "shapes": [{"positions": s.shape_positions(i)} for i in range(len(s.shapes))],
                "info": sls.describe(s, None, full=True).splitlines()}
    k = sls.Slk(data, name)
    return {"format": "slk (morph weight keys)", "frames": k.frames, "hold": k.hold,
            "group_first_track": k.group_first, "tracks": [k.track_keys(t) for t in range(len(k.codes))],
            "info": sls.describe(None, k, full=True).splitlines()}


def dump_j3danim(data: bytes, name: str) -> dict:
    import j3d_anim
    a = j3d_anim.parse(data)
    d = jsonable(a)
    d["info"] = j3d_anim.describe(a).splitlines()
    return d


DUMPERS = {"key": dump_key, "lmanim": dump_lmanim, "txp": dump_txp, "sls": dump_sls, "j3danim": dump_j3danim,
           "scene": dump_scene, "pcr": dump_pcr, "misc": dump_misc}


def conv_anim(kind: str):
    def conv(data: bytes, base: Path, ctx: dict) -> List[Path]:
        return [write_json(base.with_name(base.name + ".json"), DUMPERS[kind](data, base.name))]
    return conv


CONVERTERS = {"mdl": conv_mdl, "bmd": conv_bmd, "room": conv_room, "mp": conv_mp, "bti": conv_bti, "afc": conv_afc,
              "aw": conv_aw, "aaf": conv_aaf, "jaiseq": conv_jaiseq, "h4m": conv_h4m,
              "text": conv_text, "jmp": conv_jmp, "prm": conv_prm, "bas": conv_bas,
              "blo": conv_blo, "bfn": conv_bfn, "col": conv_col}
CONVERTERS.update({k: conv_anim(k) for k in DUMPERS})


# -- worker ---------------------------------------------------------------------

def process(item: Item, opts: Opts) -> Tuple[List[dict], List[Item]]:
    """Convert one file. Never raises: errors are reported in the manifest row."""
    t0 = time.time()
    out_root = Path(opts.out)
    base = out_root / item.out_rel
    row = {"source": item.source, "category": "", "kind": "", "status": "", "outputs": [], "size": 0,
           "note": "", "error": ""}
    children: List[Item] = []
    data = b""
    try:
        data = item.data if item.data is not None else Path(item.disc_path).read_bytes()
        row["size"] = len(data)
        if yay0.is_yay0(data):
            data = yay0.decompress(data)
            row["note"] = "Yay0"
        category, kind = classify(item.out_rel, data)
        row["category"], row["kind"] = category, kind or ""
        if category == "archive":
            arc = rarc.Rarc(data)
            for path, e in arc.walk():
                children.append(Item(f"{item.out_rel}/{safe_rel(path)}", f"{item.source}:{path}",
                                     data=arc.read(e)))
            row["status"] = "archive"
            row["note"] = (row["note"] + " " if row["note"] else "") + f"RARC, {len(children)} files"
            row["outputs"] = [item.out_rel + "/"]
        elif kind is None or category not in opts.only:
            if kind is not None:
                row["status"] = "skipped"
            elif opts.raw and "raw" in opts.only:
                write_bytes(base, data)
                row["status"] = "raw"
                row["outputs"] = [item.out_rel]
            else:
                row["status"] = "skipped"
        else:
            ctx = {"opts": opts, "item": item}
            files = CONVERTERS[kind](data, base, ctx)
            row["outputs"] = [p.relative_to(out_root).as_posix() for p in files]
            row["status"] = "converted"
            note = ctx.get("note")
            if note:
                row["note"] = (row["note"] + "; " if row["note"] else "") + note
            if ctx.get("missing"):
                row["status"] = "error"
                row["error"] = "MTL references missing textures: " + ", ".join(ctx["missing"][:5])
    except Exception as e:  # one bad file must not stop the run
        row["status"] = "error"
        tb = traceback.extract_tb(e.__traceback__)
        where = f" ({Path(tb[-1].filename).name}:{tb[-1].lineno})" if tb else ""
        row["error"] = f"{type(e).__name__}: {e}{where}"
        if opts.raw and data:
            try:
                write_bytes(base, data)
                row["outputs"].append(item.out_rel)
                row["note"] = (row["note"] + "; " if row["note"] else "") + "raw copy written"
            except OSError:
                pass
    row["seconds"] = round(time.time() - t0, 3)
    return [row], children


# -- main -----------------------------------------------------------------------

def disc_items(root: Path, limit: Optional[int]) -> List[Item]:
    files = sorted(p for p in root.rglob("*") if p.is_file())
    if limit is not None:
        files = files[:limit]
    # Largest first, so the long jobs (game.szp, the movie) start early.
    files.sort(key=lambda p: -p.stat().st_size)
    return [Item(safe_rel(p.relative_to(root).as_posix()), p.relative_to(root).as_posix(), disc_path=str(p))
            for p in files]


def dol_items(root: Path) -> List[Item]:
    """RARC archives embedded in the game's main.dol (sys/ next to files/).

    GLME01 links a 0xDD380-byte archive into .data at 0x8021E000 and mounts it at
    boot as a memory archive (see docs/formats.md, "Data embedded in main.dol").
    """
    dol_path = root.parent / "sys" / "main.dol"
    if not dol_path.is_file():
        return []
    dol = dol_path.read_bytes()
    items: List[Item] = []
    # DOL header: 7 text + 11 data section file offsets, then addresses, then sizes.
    offs = [int.from_bytes(dol[i * 4:i * 4 + 4], "big") for i in range(18)]
    sizes = [int.from_bytes(dol[0x90 + i * 4:0x94 + i * 4], "big") for i in range(18)]
    addrs = [int.from_bytes(dol[0x48 + i * 4:0x4C + i * 4], "big") for i in range(18)]
    for off, size, addr in zip(offs[7:], sizes[7:], addrs[7:]):
        sec = dol[off:off + size]
        pos = sec.find(b"RARC")
        while pos >= 0:
            arc_size = int.from_bytes(sec[pos + 4:pos + 8], "big")
            if int.from_bytes(sec[pos + 8:pos + 12], "big") == 0x20 and pos + arc_size <= len(sec):
                name = f"main.dol/rarc_{addr + pos:08X}.arc"
                items.append(Item(name, f"sys/main.dol@{addr + pos:08X}", data=sec[pos:pos + arc_size]))
                pos = sec.find(b"RARC", pos + arc_size)
            else:
                pos = sec.find(b"RARC", pos + 4)
    return items


def run(items: List[Item], opts: Opts, jobs: int) -> List[dict]:
    rows: List[dict] = []
    done_count = 0
    t0 = time.time()

    def progress():
        if done_count % 500 == 0:
            print(f"  {done_count} files processed ({time.time() - t0:.0f} s)", file=sys.stderr)

    if jobs <= 1:
        queue = list(items)
        while queue:
            r, ch = process(queue.pop(0), opts)
            rows += r
            queue[0:0] = ch
            done_count += 1
            progress()
        return rows
    with ProcessPoolExecutor(jobs) as ex:
        pending = {ex.submit(process, it, opts): it for it in items}
        while pending:
            done, _ = wait(pending, return_when=FIRST_COMPLETED)
            for f in done:
                it = pending.pop(f)
                try:
                    r, ch = f.result()
                except Exception as e:  # a worker died (e.g. out of memory)
                    r, ch = [{"source": it.source, "category": "", "kind": "", "status": "error", "outputs": [],
                              "size": 0, "note": "", "error": f"worker failed: {type(e).__name__}: {e}",
                              "seconds": 0}], []
                rows += r
                for c in ch:
                    pending[ex.submit(process, c, opts)] = c
                done_count += 1
                progress()
    return rows


def write_manifest(out: Path, rows: List[dict]) -> None:
    rows.sort(key=lambda r: r["source"])
    write_json(out / "manifest.json", rows)
    cols = ["source", "category", "kind", "status", "size", "outputs", "note", "error", "seconds"]
    with open(out / "manifest.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        for r in rows:
            w.writerow([" ".join(r[c]) if c == "outputs" else r[c] for c in cols])


def summarise(rows: List[dict], out: Path, seconds: float) -> None:
    table: Dict[str, Dict[str, int]] = {}
    for r in rows:
        cat = r["category"] or "?"
        table.setdefault(cat, {}).setdefault(r["status"], 0)
        table[cat][r["status"]] += 1
    statuses = ["converted", "archive", "raw", "skipped", "error"]
    print(f"{'category':10s}" + "".join(f"{s:>10s}" for s in statuses))
    for cat in sorted(table):
        print(f"{cat:10s}" + "".join(f"{table[cat].get(s, 0):10d}" for s in statuses))
    errors = [r for r in rows if r["status"] == "error"]
    for r in errors[:30]:
        print(f"ERROR {r['source']}: {r['error']}")
    if len(errors) > 30:
        print(f"... {len(errors) - 30} more errors in manifest.tsv")
    nfiles = size = 0
    for dirpath, _, names in os.walk(out):
        for n in names:
            nfiles += 1
            size += os.path.getsize(os.path.join(dirpath, n))
    print(f"{len(rows)} inputs, {len(errors)} errors, {nfiles} output files, "
          f"{size / 1e6:.1f} MB in {out}, {seconds:.1f} s")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("disc", type=Path, help="the disc's extracted files/ folder (or a folder containing files/)")
    ap.add_argument("out", type=Path, help="output folder")
    ap.add_argument("--only", help="comma-separated categories: " + ",".join(CATEGORIES) +
                    " (default all; archives are always unpacked; 'raw' = copy files that have no decoder)")
    ap.add_argument("--video", action="store_true", help="also decode the movie's video to .y4m (~10 minutes)")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1, help="worker processes (default: CPU count)")
    ap.add_argument("--limit", type=int, help="only the first N disc files (sorted by path), for testing")
    ap.add_argument("--raw-unknown", dest="raw", action=argparse.BooleanOptionalAction, default=True,
                    help="copy files with no decoder, or whose decoder failed, as raw bytes (default on)")
    args = ap.parse_args()

    root = args.disc
    if (root / "files").is_dir():
        root = root / "files"
    if not root.is_dir():
        print(f"error: {args.disc} is not a folder (give the extracted disc's files/ folder)", file=sys.stderr)
        return 1
    only = CATEGORIES
    if args.only:
        only = tuple(c.strip() for c in args.only.split(",") if c.strip())
        bad = [c for c in only if c not in CATEGORIES]
        if bad:
            print(f"error: unknown categories {bad}; choose from {','.join(CATEGORIES)}", file=sys.stderr)
            return 1
    out = args.out.resolve()
    if out == root.resolve() or root.resolve() in out.parents:
        print("error: the output folder must not be inside the disc folder", file=sys.stderr)
        return 1
    out.mkdir(parents=True, exist_ok=True)
    opts = Opts(str(out), only, args.video, args.raw)
    items = disc_items(root, args.limit) + dol_items(root)
    print(f"{len(items)} disc files from {root} -> {out} ({args.jobs} jobs)", file=sys.stderr)
    t0 = time.time()
    rows = run(items, opts, args.jobs)
    write_manifest(out, rows)
    summarise(rows, out, time.time() - t0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
