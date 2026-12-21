#!/usr/bin/env python3
"""Sequence archive (AudioRes/Seqs/JaiArcS.arc) and its sequence files (.bms, .com).

Everything is big-endian. Offsets inside a sequence are relative to the
start of that sequence.

Archive
  JaiArcS.arc has no header: it is the sequence files one after another.
  The index the game uses is the "BARC" chunk inside JaiInit.aaf (init
  command id 4, see aaf.py); AudioSys_SetupCore (0x8018E770) registers that
  chunk under the name "JaiArcS.hed" and only reads a separate .hed file
  when the init file carries no such chunk (no .hed file is on the disc).

  BARC chunk (AudioFileReg_GetEntry 0x801A44C0, AudioFileReg_LoadEntrySync
  0x801A4580):
    0x00 "BARC"  0x04 "----"  0x08 u32 (0)  0x0C u32 entry count
    0x10 char[16] archive file name ("JaiArcS.arc")
    0x20 entries, 0x20 bytes each:
      0x00 char[14] name      0x0E u16 alias: 0xFFFF = own data, else the
                              index of the entry whose data is used instead
      0x10 u32, 0x14 u32      (no reader found)
      0x18 u32 offset in the archive      0x1C u32 size

  Sequence sound n (sound id 0x80000000 | n, index = id & 0x3FF) uses BARC
  entry n (AudioSys_LoadSeqData 0x80190BD4).

Sequence
  A sequence is a program for the track interpreter AudioSeqTrack_Exec
  (0x801A5000). The root track starts at offset 0; tracks open child tracks,
  call and jump to absolute offsets. One command byte, then arguments:

    00..7F  note on: key = command byte, then flags, velocity;
            flags & 7 == 0: voice 0, then gate, then (flags >> 3) & 3
            duration bytes; the track waits for the duration.
            flags & 7 != 0: voice 1..7, held until a note off.
    80 nn / 88 nnnn      wait
    81..87               note off, voice n
    89..8F rr            note off, voice n - 8, with release value
    90..9F               set a ramped track parameter (AudioSeqTrack_OpSetRamp)
    A0..AF               register move / arithmetic (AudioSeqTrack_OpRegisterArith)
    B0..B7 cc mm ...     command cc with some arguments read from registers
    B8..BF rr [mm] ...   command number read from a register
    C0..FF               commands, see COMMANDS below (AudioSeq_ExecCommand,
                         tables AudioSeq_CmdArgFormats 0x80391344 and
                         AudioSeq_CmdHandlers 0x80391444)

  The full description is in docs/format_audio_seq.md.

Usage:
  jaiseq.py JaiInit.aaf JaiArcS.arc                 list the entries
  jaiseq.py JaiInit.aaf JaiArcS.arc --extract DIR   write every entry to DIR
  jaiseq.py JaiInit.aaf JaiArcS.arc --dump ENTRY    disassemble one entry
  jaiseq.py JaiInit.aaf JaiArcS.arc --check         walk everything, report
                                                    unknown commands, reads
                                                    past the end, coverage
  jaiseq.py JaiInit.aaf JaiArcS.arc --stats         commands, banks and
                                                    programs per sequence
  jaiseq.py JaiInit.aaf JaiArcS.arc --sounds        sound table and the
                                                    sound-effect call tables
  jaiseq.py JaiInit.aaf JaiArcS.arc --midi ENTRY OUT.mid [--port P=V]
                                    [--max-ticks N]  approximate MIDI export
ENTRY is an index or an entry name.
"""

import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

BARC_ENTRY_SIZE = 0x20
SOUND_ENTRY_SIZE = 0x10
SOUND_CATEGORIES = 18          # 16 sound-effect categories, sequences, streams
CAT_SEQUENCE = 16
CAT_STREAM = 17

# ---------------------------------------------------------------------------
# small readers


def _u8(d: bytes, o: int) -> int:
    return d[o]


def _u16(d: bytes, o: int) -> int:
    return struct.unpack_from(">H", d, o)[0]


def _s16(d: bytes, o: int) -> int:
    return struct.unpack_from(">h", d, o)[0]


def _u24(d: bytes, o: int) -> int:
    return (d[o] << 16) | (d[o + 1] << 8) | d[o + 2]


def _u32(d: bytes, o: int) -> int:
    return struct.unpack_from(">I", d, o)[0]


def _f32(d: bytes, o: int) -> float:
    return struct.unpack_from(">f", d, o)[0]


# ---------------------------------------------------------------------------
# JaiInit.aaf: only what is needed to find the BARC chunk and the sound table


def find_init_chunks(aaf: bytes) -> dict:
    """Walk the init command list (same rules as aaf.py parse_commands).

    Returns {"sound_table": (offset, size) or None, "barc": [(offset, size)]}.
    """
    out = {"sound_table": None, "barc": []}
    i = 0
    nwords = len(aaf) // 4
    while i < nwords:
        cid = _u32(aaf, i * 4)
        i += 1
        if cid == 0:
            break
        if cid == 1:
            if _u32(aaf, (i + 2) * 4):
                i += 6
            else:
                out["sound_table"] = (_u32(aaf, i * 4), _u32(aaf, (i + 1) * 4))
                i += 3
        elif cid in (2, 3):
            while _u32(aaf, i * 4):
                i += 3
            i += 1
        elif cid in (4, 5):
            while _u32(aaf, i * 4):
                if cid == 4:
                    out["barc"].append((_u32(aaf, i * 4), _u32(aaf, (i + 1) * 4)))
                i += 2
            i += 1
        elif cid in (6, 7):
            i += 3
        else:
            while i < nwords and _u32(aaf, i * 4):
                i += 1
            i += 1
    return out


def parse_barc(aaf: bytes, off: int) -> dict:
    """Parse the BARC chunk at offset off of the init file."""
    if aaf[off:off + 4] != b"BARC":
        raise ValueError("no BARC tag at 0x%X" % off)
    count = _u32(aaf, off + 0xC)
    arc_name = aaf[off + 0x10:off + 0x20].split(b"\0", 1)[0].decode("ascii", "replace")
    entries = []
    for i in range(count):
        e = off + 0x20 + i * BARC_ENTRY_SIZE
        entries.append({
            "index": i,
            "name": aaf[e:e + 14].split(b"\0", 1)[0].decode("ascii", "replace"),
            "alias": _u16(aaf, e + 0xE),
            "word10": _u32(aaf, e + 0x10),
            "word14": _u32(aaf, e + 0x14),
            "offset": _u32(aaf, e + 0x18),
            "size": _u32(aaf, e + 0x1C),
        })
    return {"offset": off, "tag2": aaf[off + 4:off + 8], "word8": _u32(aaf, off + 8),
            "count": count, "archive_name": arc_name, "entries": entries}


def resolve_entry(barc: dict, index: int) -> dict:
    """Follow the alias chain like AudioFileReg_GetEntry (0x801A44C0)."""
    seen = set()
    e = barc["entries"][index]
    while e["alias"] != 0xFFFF:
        if e["index"] in seen:
            raise ValueError("alias loop at entry %d" % index)
        seen.add(e["index"])
        e = barc["entries"][e["alias"]]
    return e


def entry_data(barc: dict, arc: bytes, index: int) -> bytes:
    e = resolve_entry(barc, index)
    return arc[e["offset"]:e["offset"] + e["size"]]


def find_entry(barc: dict, spec: str) -> int:
    if spec.isdigit():
        i = int(spec)
        if i < barc["count"]:
            return i
    for e in barc["entries"]:
        if e["name"].lower() == spec.lower():
            return e["index"]
    for e in barc["entries"]:
        if e["name"].lower().startswith(spec.lower()):
            return e["index"]
    raise SystemExit("no entry '%s'" % spec)


def parse_sound_table(aaf: bytes, off: int, size: int) -> dict:
    """Sound table (init command id 1), AudioSys_LoadInfoFileAndBuildTables 0x801968E4.

    0x00 u8 * 3 parameter-enable flags for sound effects, sequences, streams
    0x03 u8     (copied to the first byte of the run-time table)
    0x04 u16    total number of entries
    0x06 {u16 count, u16 first entry} * 18   16 sound-effect categories,
                                             then sequences, then streams
    0x50 entries, 16 bytes: u32 flags, u8 priority, u8 slot, u16 remap
         index, f32 pitch, u8 volume, u8 effect send, 2 bytes
    """
    t = {"offset": off, "size": size, "flags": list(aaf[off:off + 3]), "byte3": aaf[off + 3],
         "total": _u16(aaf, off + 4), "categories": []}
    for c in range(SOUND_CATEGORIES):
        count = _u16(aaf, off + 6 + 4 * c)
        first = _u16(aaf, off + 8 + 4 * c)
        ents = []
        for i in range(count):
            e = off + 0x50 + (first + i) * SOUND_ENTRY_SIZE
            ents.append({"flags": _u32(aaf, e), "priority": aaf[e + 4], "slot": aaf[e + 5],
                         "remap": _u16(aaf, e + 6), "pitch": _f32(aaf, e + 8),
                         "volume": aaf[e + 0xC], "fx": aaf[e + 0xD],
                         "tail": _u16(aaf, e + 0xE)})
        t["categories"].append({"count": count, "first": first, "entries": ents})
    return t


# ---------------------------------------------------------------------------
# command tables

# Arguments of commands C0..FF as AudioSeq_CmdArgFormats (0x80391344) gives
# them: b = u8, h = u16, t = u24, r = one byte naming a register or port.
# Names are descriptive names of our own; the handler of command XX is
# AudioSeq_CmdXX.
COMMANDS: Dict[int, Tuple[str, str]] = {
    0xC1: ("open_track", "bt"), 0xC2: ("open_sibling", "bt"), 0xC3: ("call", "t"),
    0xC4: ("call_if", ""), 0xC5: ("ret", ""), 0xC6: ("ret_if", "b"),
    0xC7: ("jump_slot1", "t"), 0xC8: ("jump_if", ""), 0xC9: ("loop_start", "h"),
    0xCA: ("loop_end", ""), 0xCB: ("read_port", "bb"), 0xCC: ("write_port", "br"),
    0xCD: ("test_port_in", "b"), 0xCE: ("test_port_out", "b"), 0xCF: ("wait_reg", "r"),
    0xD0: ("set_id", "hh"), 0xD1: ("write_parent_port", "br"),
    0xD2: ("write_child_port", "br"), 0xD4: ("set_last_key", "b"),
    0xD5: ("time_mode", "b"), 0xD6: ("osc_preset", "b"), 0xD7: ("env_table", "bt"),
    0xD8: ("env_custom", "hhhhh"), 0xD9: ("transpose", "b"), 0xDA: ("close_track", "b"),
    0xDB: ("ext_word8", "b"), 0xDC: ("update_outputs", "h"), 0xDD: ("set_param126", "bh"),
    0xDE: ("pause_mask", "b"), 0xDF: ("intr_on", "bt"), 0xE0: ("intr_off", "b"),
    0xE1: ("intr_clear_busy", ""), 0xE2: ("intr_set_busy", ""), 0xE3: ("intr_ret", ""),
    0xE4: ("timer", "bh"), 0xE5: ("register_track", ""), 0xE6: ("unregister_track", ""),
    0xE7: ("callback", "h"), 0xE8: ("release_all", ""), 0xE9: ("finish_releases", ""),
    0xEA: ("wait24", "t"), 0xEB: ("set_regs_8_12", "bbbbb"), 0xEC: ("set_coefs", "hhhh"),
    0xED: ("load_coefs", "t"), 0xEE: ("attach_ext", "t"), 0xEF: ("blend_modes", "bbb"),
    0xF0: ("osc_route", "b"), 0xF1: ("coef_preset", "b"), 0xF2: ("osc_config", "btt"),
    0xFB: ("print", ""), 0xFC: ("nop", ""), 0xFD: ("tempo", "h"), 0xFE: ("timebase", "h"),
    0xFF: ("end", ""),
}
# Slots of the two tables that have no handler; the interpreter would call
# a null pointer for these.
NO_HANDLER = (0xC0, 0xD3, 0xF3, 0xF4, 0xF5, 0xF6, 0xF7, 0xF8, 0xF9, 0xFA)

RAMP_SLOTS = {0: "volume", 1: "pitch", 2: "fx_send", 3: "pan", 4: "surround",
              6: "osc_6", 7: "osc_7", 8: "osc_8", 9: "osc_9", 10: "osc_10",
              12: "coef_0", 13: "coef_1", 14: "coef_2", 15: "coef_3",
              16: "pause_volume", 17: "slot_17"}
REG_OPS = {0x00: "set", 0x01: "add", 0x02: "mul", 0x03: "cmp", 0x0A: "table", 0x0B: "sub",
           0x10: "shift", 0x20: "ashift", 0x30: "and", 0x40: "or", 0x50: "xor",
           0x60: "neg", 0x90: "rand"}
SPECIAL_REGS = {0x20: "bank", 0x21: "program", 0x22: "r00:r01", 0x23: "r04:r05",
                0x28: "x0", 0x29: "x1", 0x2A: "x2", 0x2B: "x3", 0x2C: "child_bits",
                0x2D: "free_voice_bits", 0x2E: "r0D.lo", 0x2F: "r0D.hi", 0x30: "loop_count"}
CONDITIONS = {0: "always", 1: "zero", 2: "nonzero", 3: "one", 4: "negative", 5: "positive"}


def reg_name(r: int) -> str:
    if r in SPECIAL_REGS:
        return SPECIAL_REGS[r]
    return "r%02X" % r


def regport_name(r: int) -> str:
    """Name for a byte read by AudioSeqTrack_ReadRegOrPort (0x801A6360)."""
    if r >= 0x40:
        return "port%X" % (r - 0x40)
    return reg_name(r)


class Ins:
    """One decoded command."""
    __slots__ = ("pc", "size", "kind", "op", "cmd", "name", "args", "text", "refs", "flow",
                 "unknown", "f")

    def __init__(self, pc):
        self.pc = pc
        self.size = 0
        self.kind = ""          # note, wait, noteoff, ramp, reg, cmd
        self.op = 0             # first byte
        self.cmd = None         # command number C0..FF for kind "cmd"
        self.name = ""          # short name used in statistics
        self.args = []          # list of (type, value); type b/h/t/r
        self.text = ""
        self.refs = []          # (kind, offset): track call jump intr table env coef ext
        self.flow = "next"      # next, end, ret, iret, jump (no fall through)
        self.unknown = False
        self.f = {}             # decoded fields


class _Reader:
    def __init__(self, d, p):
        self.d = d
        self.p = p

    def b(self):
        v = self.d[self.p]
        self.p += 1
        return v

    def h(self):
        return (self.b() << 8) | self.b()

    def t(self):
        return (self.b() << 16) | (self.b() << 8) | self.b()


def decode(d: bytes, pc: int) -> Ins:
    """Decode the command at pc. Raises IndexError when it runs off the data."""
    r = _Reader(d, pc)
    ins = Ins(pc)
    op = r.b()
    ins.op = op
    f = ins.f
    if op < 0x80:
        # note on (the branch of AudioSeqTrack_Exec that starts at 0x801A5288)
        flags = r.b()
        vel = r.b()
        f.update(key=op, flags=flags, vel=vel)
        key_txt = regport_name(op) if flags & 0x80 else str(op)
        vel_txt = regport_name(vel - 0x80) if vel >= 0x80 else str(vel)
        extra = ""
        if flags & 0x40:
            extra += " glide"
        if flags & 0x20:
            extra += " tie"
        if flags & 7 == 0:
            gate = r.b()
            nb = (flags >> 3) & 3
            dur = 0
            for _ in range(nb):
                dur = (dur << 8) | r.b()
            f.update(voice=0, gate=gate, dur_bytes=nb, dur=dur)
            gate_txt = regport_name(gate - 0x80) if gate >= 0x80 else str(gate)
            dur_txt = regport_name(dur - 0x80) if (nb == 1 and dur >= 0x80) else str(dur)
            ins.text = "note     key=%s vel=%s gate=%s dur=%s%s" % (key_txt, vel_txt, gate_txt,
                                                                 dur_txt, extra)
            ins.name = "note_timed"
        else:
            sel = (flags >> 3) & 3
            f.update(voice=flags & 7, voice_from_reg=sel != 0)
            voice_txt = regport_name((flags & 7) - 1) if sel else str(flags & 7)
            ins.text = "note_on  voice=%s key=%s vel=%s%s" % (voice_txt, key_txt, vel_txt, extra)
            ins.name = "note_on"
        ins.kind = "note"
    elif op < 0x90:
        n = op & 0xF
        if n == 0 or n == 8:
            ticks = r.b() if n == 0 else r.h()
            f.update(ticks=ticks)
            ins.kind = "wait"
            ins.name = "wait" if n == 0 else "wait16"
            ins.text = "wait     %d" % ticks
        else:
            ins.kind = "noteoff"
            if n < 8:
                f.update(voice=n, release=0)
                ins.name = "note_off"
                ins.text = "note_off voice=%d" % n
            else:
                rel = r.b()
                f.update(voice=n - 8, release=rel)
                ins.name = "note_off_rel"
                ins.text = "note_off voice=%d release=%d" % (n - 8, rel)
    elif op < 0xA0:
        # AudioSeqTrack_OpSetRamp 0x801A5900
        n = op & 0xF
        slot = r.b()
        vt = n & 0xC
        if vt == 0:
            v = r.b()
            vtxt = reg_name(v)
            val = None
        elif vt == 4:
            val = r.b()
            vtxt = str(val)
        elif vt == 8:
            v = r.b()
            val = (v - 0x100 if v >= 0x80 else v) << 8
            vtxt = "%d<<8" % (v - 0x100 if v >= 0x80 else v)
        else:
            v = r.h()
            val = v - 0x10000 if v >= 0x8000 else v
            vtxt = str(val)
        dt = n & 3
        if dt == 0:
            dur = 0
            dtxt = ""
        elif dt == 1:
            dur = None
            dtxt = " time=%s" % reg_name(r.b())
        elif dt == 2:
            dur = r.b()
            dtxt = " time=%d" % dur
        else:
            dur = r.h()
            dtxt = " time=%d" % dur
        f.update(slot=slot, value=val, time=dur)
        ins.kind = "ramp"
        ins.name = "ramp_%X" % n
        ins.text = "ramp     %s = %s%s" % (RAMP_SLOTS.get(slot, "slot_%d" % slot), vtxt, dtxt)
    elif op < 0xB0:
        # AudioSeqTrack_OpRegisterArith 0x801A5C20
        n = op & 0xF
        st = n & 0xC
        o = n & 3
        esize = None
        base = None
        x = n
        if n == 0xB:
            st = 0
            o = 0xB
        if n == 0xA:
            x = r.b()
            st = x & 0xC
            esize = (x >> 4) + 4
            o = 0xA
        if x & 0xF == 9:
            y = r.b()
            st = y & 0xC
            o = y & 0xF0
            if st == 8:
                st = 0x10
        dst = r.b()
        if o == 0xA:
            base = r.b()
        if st == 0:
            sv = r.b()
            src = ("reg", sv)
            stxt = reg_name(sv)
        elif st == 4:
            sv = r.b()
            src = ("u8", sv)
            stxt = "#%d" % sv
        elif st == 8:
            sv = r.b()
            src = ("imm", sv << 8)
            stxt = "#%d<<8" % sv
        elif st == 0xC:
            sv = r.h()
            src = ("imm", sv)
            stxt = "#0x%04X" % sv
        else:
            src = ("none", 0)
            stxt = "-"
        f.update(regop=o, dst=dst, src=src, base=base, esize=esize)
        ins.kind = "reg"
        oname = REG_OPS.get(o, "op%02X" % o)
        ins.name = "reg_" + oname
        if o == 0xA:
            ins.text = "reg      %s = table[%s] at %s (element code %d)" % (
                reg_name(dst), stxt, reg_name(base), esize)
        elif o == 0:
            ins.text = "reg      %s = %s" % (reg_name(dst), stxt)
        else:
            ins.text = "reg      %s %s %s" % (reg_name(dst), oname, stxt)
        if o not in REG_OPS:
            ins.unknown = True
    else:
        mask = 0
        prefix = ""
        if op < 0xC0:
            # AudioSeq_ExecCommandRegArgs 0x801A8BE0
            n = op & 7
            if op & 8:
                opreg = r.b()
                if n:
                    r.b()
                ins.kind = "cmd"
                ins.name = "cmd_from_reg"
                ins.text = "cmd_from_reg %s (not followed: command number comes from a register)" \
                    % reg_name(opreg)
                ins.unknown = True
                ins.flow = "end"
                ins.size = r.p - pc
                return ins
            cmd = r.b()
            m = r.b()
            for i in range(n + 1):
                if m & 0x80:
                    mask |= 3 << (2 * i)
                m = (m << 1) & 0xFF
            prefix = "regargs "
        else:
            cmd = op
        ins.kind = "cmd"
        ins.cmd = cmd
        if cmd not in COMMANDS:
            ins.name = "unknown_%02X" % cmd
            ins.text = "%sunknown command %02X" % (prefix, cmd)
            ins.unknown = True
            ins.flow = "end"
            ins.size = r.p - pc
            return ins
        name, fmt = COMMANDS[cmd]
        ins.name = name
        args = []
        for i, c in enumerate(fmt):
            if (mask >> (2 * i)) & 3:
                c = "r"
            if c == "b":
                args.append(("b", r.b()))
            elif c == "h":
                args.append(("h", r.h()))
            elif c == "t":
                args.append(("t", r.t()))
            else:
                args.append(("r", r.b()))
        ins.args = args
        txt = []
        for c, v in args:
            if c == "r":
                txt.append(regport_name(v))
            elif c == "t":
                txt.append("@%06X" % v)
            elif c == "h":
                txt.append("0x%04X" % v if cmd in (0xD0, 0xDC, 0xDD) else str(v))
            else:
                txt.append(str(v))

        def imm(i):
            return args[i][1] if args[i][0] != "r" else None

        if cmd in (0xC4, 0xC8):
            # AudioSeq_CmdC4 0x801A7780 reads its own bytes
            c = r.b()
            f["cond"] = c & 0xF
            txt.append(CONDITIONS.get(c & 0xF, "never(%d)" % (c & 0xF)))
            if c & 0x80:
                rg = r.b()
                if c & 0x40:
                    if c & 0x20:
                        tb = r.b()
                        f["target"] = ("table_reg", rg, tb)
                        txt.append("table at %s [%s]" % (reg_name(tb), reg_name(rg)))
                    else:
                        tb = r.t()
                        f["target"] = ("table", rg, tb)
                        txt.append("table @%06X [%s]" % (tb, reg_name(rg)))
                        ins.refs.append(("table", tb))
                else:
                    f["target"] = ("reg", rg)
                    txt.append("to %s" % reg_name(rg))
            else:
                tg = r.t()
                f["target"] = ("abs", tg)
                txt.append("@%06X" % tg)
                ins.refs.append(("call" if cmd == 0xC4 else "jump", tg))
            if cmd == 0xC8 and c & 0xF == 0:
                ins.flow = "jump"
        elif cmd == 0xFB:
            # AudioSeq_CmdFB 0x801A88C0
            s = b""
            nargs = 0
            while True:
                ch = r.b()
                if ch == 0:
                    break
                if ch == 0x5C:
                    ch = r.b()
                    if ch == 0:
                        break
                    s += bytes([ch])
                    continue
                s += bytes([ch])
                if ch == 0x25:
                    ch = r.b()
                    if ch == 0:
                        break
                    s += bytes([ch])
                    nargs += 1
            txt.append(repr(s.decode("ascii", "replace")))
            for _ in range(nargs):
                txt.append(str(r.b()))
        elif cmd in (0xC1, 0xC2):
            if imm(1) is not None:
                ins.refs.append(("track", imm(1)))
        elif cmd == 0xC3:
            if imm(0) is not None:
                ins.refs.append(("call", imm(0)))
        elif cmd == 0xC7:
            # the handler takes its target from argument slot 1, which this
            # command does not fill; where it goes is not determined
            ins.flow = "end"
        elif cmd == 0xDF:
            if imm(1) is not None:
                ins.refs.append(("intr", imm(1)))
        elif cmd == 0xD7:
            if imm(1) is not None:
                ins.refs.append(("env", imm(1)))
        elif cmd == 0xED:
            if imm(0) is not None:
                ins.refs.append(("coef", imm(0)))
        elif cmd == 0xEE:
            if imm(0) is not None:
                ins.refs.append(("ext", imm(0)))
        elif cmd == 0xF2:
            a0 = imm(0)
            if a0 is not None:
                if a0 & 0x40 and imm(1):
                    ins.refs.append(("env", imm(1)))
                if a0 & 0x20 and imm(2):
                    ins.refs.append(("env", imm(2)))
        elif cmd == 0xFF:
            ins.flow = "end"
        elif cmd == 0xC5:
            ins.flow = "ret"
        elif cmd == 0xE3:
            ins.flow = "iret"
        elif cmd == 0xC6:
            c = imm(0)
            if c is not None:
                f["cond"] = c & 0xF
                txt[0] = CONDITIONS.get(c & 0xF, "never(%d)" % (c & 0xF))
                if c & 0xF == 0:
                    ins.flow = "ret"
        ins.text = "%s%-8s %s" % (prefix, name, " ".join(txt))
        ins.text = ins.text.rstrip()
    ins.size = r.p - pc
    return ins


# ---------------------------------------------------------------------------
# static walk

COV_NONE, COV_CODE, COV_TABLE, COV_DATA = 0, 1, 2, 3
ENV_ROW = 6                    # s16 mode, s16 time, s16 value (format_audio_bank.md)


class Walk:
    """Result of walking one sequence from offset 0."""

    def __init__(self, data: bytes):
        self.data = data
        self.code: Dict[int, Ins] = {}
        self.labels: Dict[int, set] = defaultdict(set)
        self.tables: Dict[int, List[int]] = {}
        self.data_refs: Dict[int, set] = defaultdict(set)
        self.cov = bytearray(len(data))
        self.unknown: List[int] = []         # offsets of unknown commands
        self.past_end: List[int] = []        # offsets whose decoding ran off the data
        self.bad_targets: List[Tuple[str, int]] = []
        self.overlaps: List[int] = []        # commands that start inside another command
        self.unresolved: List[int] = []      # calls/jumps through registers

    def covered(self, kind=None) -> int:
        if kind is None:
            return sum(1 for x in self.cov if x)
        return sum(1 for x in self.cov if x == kind)

    def tail_padding(self) -> int:
        """Zero bytes at the end of the file that nothing reaches."""
        n = 0
        p = len(self.data)
        while p > 0 and self.data[p - 1] == 0 and not self.cov[p - 1]:
            p -= 1
            n += 1
        return n

    def unreached_ranges(self) -> List[Tuple[int, int]]:
        """(start, end) ranges nothing reaches, without the zero padding at the end."""
        end = len(self.data) - self.tail_padding()
        out = []
        p = 0
        while p < end:
            if not self.cov[p]:
                q = p
                while q < end and not self.cov[q]:
                    q += 1
                out.append((p, q))
                p = q
            else:
                p += 1
        return out


def walk_sequence(data: bytes) -> Walk:
    """Follow every statically visible path from offset 0.

    Targets followed: child tracks (C1/C2), calls and jumps (C3/C4/C8) with
    an immediate target, interrupt handlers (DF) and the entries of call
    tables used by C4/C8. A table has no stored length: entries are taken
    while they do not run into bytes already reached, the start of another
    referenced object, or a value outside the file.
    """
    w = Walk(data)
    size = len(data)
    work = [0]
    w.labels[0].add("root")

    def run():
        while work:
            pc = work.pop()
            while pc not in w.code:
                if pc >= size:
                    w.bad_targets.append(("pc", pc))
                    break
                if w.cov[pc]:
                    w.overlaps.append(pc)
                try:
                    ins = decode(data, pc)
                except IndexError:
                    w.past_end.append(pc)
                    break
                w.code[pc] = ins
                for i in range(ins.size):
                    if w.cov[pc + i] == COV_NONE:
                        w.cov[pc + i] = COV_CODE
                if ins.unknown:
                    w.unknown.append(pc)
                if ins.kind == "cmd" and ins.f.get("target", ("",))[0] in ("reg", "table_reg"):
                    w.unresolved.append(pc)
                for kind, t in ins.refs:
                    if kind in ("track", "call", "jump", "intr"):
                        if t >= size:
                            w.bad_targets.append((kind, t))
                            continue
                        w.labels[t].add(kind)
                        work.append(t)
                    elif kind == "table":
                        w.tables.setdefault(t, [])
                    else:
                        w.data_refs[t].add(kind)
                if ins.flow != "next":
                    break
                pc += ins.size

    def mark_data():
        # data objects with a known shape
        for off, kinds in sorted(w.data_refs.items()):
            if "env" in kinds:
                p = off
                while p + ENV_ROW <= size:
                    mode = _s16(data, p)
                    for i in range(ENV_ROW):
                        if w.cov[p + i] == COV_NONE:
                            w.cov[p + i] = COV_DATA
                    p += ENV_ROW
                    if mode > 12:
                        break
            if "coef" in kinds:
                for i in range(16):
                    if off + i < size and w.cov[off + i] == COV_NONE:
                        w.cov[off + i] = COV_DATA

    run()
    mark_data()
    # call tables
    changed = True
    while changed:
        changed = False
        for tb in sorted(w.tables):
            lst = w.tables[tb]
            while True:
                p = tb + 3 * len(lst)
                if p + 3 > size or w.cov[p] or w.cov[p + 1] or w.cov[p + 2]:
                    break
                if lst and (p in w.tables or p in w.data_refs):
                    break
                v = _u24(data, p)
                if v >= size:
                    break
                lst.append(v)
                w.cov[p] = w.cov[p + 1] = w.cov[p + 2] = COV_TABLE
                w.labels[v].add("table")
                work.append(v)
                changed = True
                run()
                mark_data()
    return w


def decode_orphan(w: Walk, start: int, end: int) -> dict:
    """Try to read an unreached range as commands.

    Returns {"ok": bool, "ins": [...], "end": offset}. ok means the bytes
    from start to "end" decode without unknown commands and without
    leaving the range. "end" is the range end, or an earlier command
    boundary after a command that does not fall through when only zero
    bytes follow it (padding in front of an aligned table).
    """
    data = w.data
    pc = start
    out = []
    while pc < end:
        if out and out[-1].flow != "next" and not any(data[pc:end]):
            break
        try:
            ins = decode(data, pc)
        except IndexError:
            return {"ok": False, "ins": [], "end": end}
        if ins.unknown or pc + ins.size > end:
            return {"ok": False, "ins": [], "end": end}
        out.append(ins)
        pc += ins.size
    return {"ok": True, "ins": out, "end": pc}


def classify_unreached(w: Walk) -> List[dict]:
    """Describe every unreached range.

    kind: "zero" (only zero bytes), "terminators" (only end / return
    commands, as left behind after a jump that never falls through),
    "commands" (decodes cleanly as commands: code nothing refers to),
    "undecoded" (does not decode cleanly).
    """
    res = []
    for a, b in w.unreached_ranges():
        raw = w.data[a:b]
        if not any(raw):
            res.append({"start": a, "end": b, "kind": "zero", "ins": []})
            continue
        o = decode_orphan(w, a, b)
        if not o["ok"]:
            res.append({"start": a, "end": b, "kind": "undecoded", "ins": []})
            continue
        names = [i.name for i in o["ins"]]
        kind = "terminators" if all(n in ("end", "ret", "ret_if") for n in names) else "commands"
        res.append({"start": a, "end": o["end"], "kind": kind, "ins": o["ins"]})
        if o["end"] < b:
            res.append({"start": o["end"], "end": b, "kind": "zero", "ins": []})
    return res


# ---------------------------------------------------------------------------
# bank / program use (all paths)

DEFAULT_REG6 = (0, 0xF0)        # AudioSeqTrack_Init 0x801A93E0: root register 6 = 0x00F0


def trace_programs(w: Walk) -> dict:
    """Follow every path and record the bank and program in effect at each note.

    Register 6 holds the bank id (high byte) and program (low byte);
    AudioSeqTrack_NoteOn (0x801A8CA0) reads it for every note. Child tracks
    start with the parent's value (AudioSeqTrack_Init). A byte set from a
    register, port or table is recorded as None.
    Returns Counter{(bank, program): number of note commands reached with it}.
    """
    data = w.data
    size = len(data)
    sites = set()
    seen = set()
    work = [(0, DEFAULT_REG6, ())]
    cache: Dict[int, Optional[Ins]] = {}

    def get(pc):
        if pc in w.code:
            return w.code[pc]
        if pc not in cache:
            try:
                cache[pc] = decode(data, pc) if pc < size else None
            except IndexError:
                cache[pc] = None
        return cache[pc]

    while work:
        st = work.pop()
        if st in seen:
            continue
        seen.add(st)
        pc, reg6, stack = st
        ins = get(pc)
        if ins is None or ins.unknown:
            continue
        nxt = pc + ins.size
        f = ins.f
        if ins.kind == "note":
            sites.add((pc, reg6))
        elif ins.kind == "reg":
            dst = f["dst"]
            if dst in (6, 0x20, 0x21) and f["regop"] != 3:
                kind, v = f["src"]
                known = f["regop"] == 0 and kind in ("u8", "imm")
                bank, prog = reg6
                if dst == 6:
                    reg6 = ((v >> 8) & 0xFF, v & 0xFF) if known else (None, None)
                elif dst == 0x20:
                    reg6 = (v & 0xFF if known else None, prog)
                else:
                    reg6 = (bank, v & 0xFF if known else None)
        elif ins.kind == "cmd":
            cmd = ins.cmd
            if cmd in (0xC1, 0xC2) and ins.args[1][0] == "t":
                mode_default = ins.args[0][0] == "b" and (ins.args[0][1] >> 6) & 2
                child6 = DEFAULT_REG6 if mode_default else reg6
                if cmd == 0xC2:
                    child6 = (None, None)
                work.append((ins.args[1][1], child6, ()))
            elif cmd == 0xDF and ins.args[1][0] == "t":
                work.append((ins.args[1][1], reg6, stack))
            elif cmd in (0xC3, 0xC4, 0xC8):
                targets = []
                if cmd == 0xC3:
                    if ins.args[0][0] == "t":
                        targets = [ins.args[0][1]]
                else:
                    tg = f["target"]
                    if tg[0] == "abs":
                        targets = [tg[1]]
                    elif tg[0] == "table":
                        targets = w.tables.get(tg[2], [])
                for t in targets:
                    if cmd == 0xC8:
                        work.append((t, reg6, stack))
                    elif len(stack) < 8:
                        work.append((t, reg6, stack + (("c", nxt),)))
            elif cmd == 0xC9:
                if len(stack) < 8:
                    work.append((nxt, reg6, stack + (("l", nxt),)))
                continue
            elif cmd == 0xCA:
                if stack and stack[-1][0] == "l":
                    work.append((stack[-1][1], reg6, stack))
                    work.append((nxt, reg6, stack[:-1]))
                    continue
            if ins.flow == "ret" or cmd == 0xC6:
                if stack:
                    work.append((stack[-1][1], reg6, stack[:-1]))
            if ins.flow != "next":
                continue
        work.append((nxt, reg6, stack))
    pairs = Counter()
    for _pc, reg6 in sites:
        pairs[reg6] += 1
    return pairs


# ---------------------------------------------------------------------------
# tick simulation (for the MIDI export)


def _s8(v):
    v &= 0xFF
    return v - 0x100 if v >= 0x80 else v


def _sx16(v):
    v &= 0xFFFF
    return v - 0x10000 if v >= 0x8000 else v


class SimTrack:
    def __init__(self, sim, parent, index, pc, mode):
        self.sim = sim
        self.parent = parent
        self.index = index
        self.path = "root" if parent is None else "%s.%X" % (parent.path, index)
        self.pc = pc
        self.wait = 0
        self.stack: List[int] = []
        self.loops: List[int] = []
        self.children: List[Optional["SimTrack"]] = [None] * 16
        self.regs = [0] * 0x20
        self.xregs = [0] * 4
        self.ports = [[0, 0, 0] for _ in range(16)]     # in flag, out flag, value
        self.voices: Dict[int, int] = {}                # voice slot -> sounding key
        self.voice_end: Dict[int, int] = {}             # voice slot -> tick the timed note ends
        self.transpose = 0
        self.eff_transpose = 0
        self.acc = 0.0
        self.own_tempo = False
        self.intr_busy = 0
        self.intr_pending = 0
        self.intr_enabled = 0
        self.intr_handlers = [0] * 8
        self.saved_pc = 0
        self.saved_wait = 0
        self.timer = 0
        self.timer_reload = 0
        self.timer_repeat = 0
        if parent is None or mode & 2:
            self.regs[6] = 0x00F0
            self.regs[7] = 12
            self.regs[8:13] = [0, 1, 1, 0x7FFF, 0x4000]
            self.regs[13] = 0x40
        else:
            for i in (6, 7, 8, 9, 10, 11, 12, 13):
                self.regs[i] = parent.regs[i]
        if parent is None:
            self.tempo = 120
            self.timebase = 48
        else:
            self.tempo = parent.tempo
            self.timebase = parent.timebase

    # AudioSeqTrack_GetRegisterValue 0x801A60C0
    def get(self, r):
        if r < 3:
            return self.regs[r] & 0xFF
        if r == 0x20:
            return (_sx16(self.regs[6]) >> 8) & 0xFFFF
        if r == 0x21:
            return self.regs[6] & 0xFF
        if r == 0x22:
            return ((self.regs[0] & 0xFF) << 8) | (self.regs[1] & 0xFF)
        if r == 0x2C:
            return sum(1 << i for i, c in enumerate(self.children) if c is not None)
        if r == 0x2D:
            return sum(1 << i for i in range(8) if i not in self.voices)
        if r == 0x30:
            return self.loops[-1] if self.loops else 0
        if 0x28 <= r <= 0x2B:
            return self.xregs[r - 0x28] & 0xFFFF
        if r < 0x20:
            return self.regs[r] & 0xFFFF
        self.sim.warn("read of register 0x%02X" % r)
        return 0

    def get_regport(self, r):
        if r >= 0x40:
            return self.ports[(r - 0x40) & 0xF][2]
        return self.get(r)

    # AudioSeqTrack_WriteRegister 0x801A5AC0 and the end of OpRegisterArith
    def put(self, r, v):
        v &= 0xFFFF
        if r < 3:
            self.regs[r] = v & 0xFF
            self.regs[3] = _s8(v) & 0xFFFF
        elif r == 0x20:
            self.regs[6] = ((v << 8) & 0xFF00) | (self.regs[6] & 0xFF)
        elif r == 0x21:
            self.regs[6] = (self.regs[6] & 0xFF00) | (v & 0xFF)
        elif r == 0x22:
            self.regs[0] = (v >> 8) & 0xFF
            self.regs[1] = v & 0xFF
            self.regs[3] = _s8(v) & 0xFFFF
        elif r == 0x2E:
            self.regs[13] = (self.regs[13] & 0xFF00) | (v & 0xFF)
        elif r == 0x2F:
            self.regs[13] = ((v << 8) & 0xFF00) | (self.regs[13] & 0xFF)
        elif 0x28 <= r <= 0x2B:
            self.xregs[r - 0x28] = v
        elif r < 0x20:
            self.regs[r] = v
            self.regs[3] = v
        else:
            self.sim.warn("write of register 0x%02X" % r)

    def condition(self, c):
        """AudioSeqTrack_TestCondition 0x801A4E80 (on register 3)."""
        v = self.regs[3] & 0xFFFF
        c &= 0xF
        if c == 0:
            return True
        if c == 1:
            return v == 0
        if c == 2:
            return v != 0
        if c == 3:
            return v == 1
        if c == 4:
            return v >= 0x8000
        if c == 5:
            return v < 0x8000
        return False

    def signature(self):
        return (self.path, self.pc, self.wait, tuple(self.stack), tuple(self.loops),
                tuple(self.regs), tuple(self.xregs), tuple(p[2] for p in self.ports),
                tuple(p[0] for p in self.ports), self.transpose, self.tempo, self.own_tempo,
                tuple(sorted(self.voices.items())),
                tuple(sorted((k, v - self.sim.tick) for k, v in self.voice_end.items())),
                self.intr_busy, self.intr_pending, self.intr_enabled, round(self.acc, 6),
                tuple(c.signature() if c else None for c in self.children))


class Simulation:
    """Run a sequence tick by tick the way AudioSeqTrack_Exec does.

    Only what decides timing and notes is modelled: waits, notes, calls,
    jumps, loops, child tracks, registers, ports between tracks, tempo and
    timebase, transpose, the track interrupts raised from inside the
    sequence. The game side is absent: ports written by the game keep the
    values given in `ports`, the callback (E7) returns 0, random values are
    0, a game-requested interrupt never arrives.
    """

    def __init__(self, data: bytes, ports: Optional[Dict[int, int]] = None,
                 max_ticks: int = 400000):
        self.data = data
        self.max_ticks = max_ticks
        self.tick = 0
        self.events: List[tuple] = []     # (tick, seq, path, kind, values)
        self.seq = 0
        self.warnings = Counter()
        self.note_count = 0
        self.cmd_count = Counter()
        self.root = SimTrack(self, None, 0, 0, 0)
        for p, v in (ports or {}).items():
            self.root.ports[p & 0xF][2] = v & 0xFFFF
            self.root.ports[p & 0xF][0] = 1
        self.reason = ""
        self.end_tick = 0
        self.cache: Dict[int, Ins] = {}
        self.active = False            # a command ran in the current tick
        self.loop_start_tick = None

    def warn(self, s):
        self.warnings[s] += 1

    def emit(self, path, kind, *values):
        self.events.append((self.tick, self.seq, path, kind, values))
        self.seq += 1

    def fetch(self, pc):
        ins = self.cache.get(pc)
        if ins is None:
            ins = decode(self.data, pc)
            self.cache[pc] = ins
        return ins

    # --- notes -------------------------------------------------------------
    def note_off(self, t, voice):
        key = t.voices.pop(voice, None)
        t.voice_end.pop(voice, None)
        if key is not None:
            self.emit(t.path, "off", key)

    def all_off(self, t):
        for v in list(t.voices):
            self.note_off(t, v)

    def close(self, t):
        """AudioSeqTrack_Close 0x801A9C20: notes off, children closed."""
        self.all_off(t)
        for i, c in enumerate(t.children):
            if c is not None:
                self.close(c)
                t.children[i] = None

    def expire(self, t):
        for v, end in list(t.voice_end.items()):
            if end <= self.tick:
                self.note_off(t, v)

    # --- one track, one tick -------------------------------------------------
    def check_interrupt(self, t):
        """AudioSeqTrack_CheckInterrupt 0x801A7600."""
        if t.intr_busy:
            return
        for n in range(8):
            bit = 1 << n
            if t.intr_enabled & bit and t.intr_pending & bit:
                t.saved_pc = t.pc
                t.pc = t.intr_handlers[n]
                t.intr_busy = bit
                t.saved_wait = t.wait
                t.wait = 0
                t.intr_pending ^= bit
                return

    def raise_intr(self, t, n):
        if t.intr_enabled & (1 << n):
            t.intr_pending |= 1 << n

    def write_port(self, t, port, value):
        """AudioSeqTrack_WritePort 0x801A6560."""
        if t is None:
            return
        t.ports[port][2] = value & 0xFFFF
        t.ports[port][0] = 1
        if port == 0:
            self.raise_intr(t, 3)
        if port == 1:
            self.raise_intr(t, 4)

    def exec_track(self, t) -> int:
        if t.parent is not None and t.own_tempo:
            ratio = t.tempo / t.parent.tempo if t.parent.tempo else 1.0
            t.acc += min(ratio, 1.0)
            if t.acc < 1.0:
                return 0
            t.acc -= 1.0
        t.eff_transpose = (t.transpose + (t.parent.eff_transpose if t.parent else 0)) & 0xFF
        self.raise_intr(t, 7)
        if t.timer:
            t.timer -= 1
            if t.timer == 0:
                self.raise_intr(t, 6)
                if t.timer_repeat:
                    t.timer_repeat -= 1
                    if t.timer_repeat:
                        t.timer = t.timer_reload
                else:
                    t.timer = t.timer_reload
        self.check_interrupt(t)
        self.expire(t)
        run = True
        if t.wait == -1:
            if 0 in t.voices:
                run = False
            else:
                t.wait = 0
        if run and t.wait > 0:
            t.wait -= 1
            if t.wait != 0:
                run = False
        if run:
            budget = 100000
            while True:
                budget -= 1
                if budget == 0:
                    self.warn("track %s runs without waiting" % t.path)
                    self.reason = "a track runs without waiting"
                    return -2
                res = self.step(t)
                if res == 1:
                    break
                if res == 2:
                    self.check_interrupt(t)
                    if t.wait != 0:
                        # the saved wait counts on; AudioSeqTrack_Exec re-enters
                        # its wait handling here
                        if t.wait > 0:
                            t.wait -= 1
                            if t.wait != 0:
                                break
                        else:
                            break
                elif res == 3:
                    return -1
        for i, c in enumerate(t.children):
            if c is not None:
                r = self.exec_track(c)
                if r == -2:
                    return -2
                if r == -1:
                    self.close(c)
                    t.children[i] = None
        return 0

    def jump(self, t, ins, target):
        t.pc = target

    def resolve_target(self, t, ins):
        tg = ins.f["target"]
        if tg[0] == "abs":
            return tg[1]
        if tg[0] == "table":
            return _u24(self.data, tg[2] + 3 * t.get(tg[1]))
        if tg[0] == "table_reg":
            return _u24(self.data, t.get(tg[2]) + 3 * t.get(tg[1]))
        return t.get(tg[1])

    def arg(self, t, ins, i):
        c, v = ins.args[i]
        return t.get_regport(v) if c == "r" else v

    def step(self, t) -> int:
        """Run one command. 0 continue, 1 end of tick, 2 re-check interrupts, 3 track ends."""
        try:
            ins = self.fetch(t.pc)
        except IndexError:
            self.warn("read past the end at 0x%X" % t.pc)
            return 3
        t.pc += ins.size
        f = ins.f
        self.active = True
        self.cmd_count[ins.name] += 1
        if ins.unknown:
            self.warn("unknown command at 0x%X" % ins.pc)
            return 3
        if ins.kind == "note":
            key = (f["key"] + t.eff_transpose) & 0xFF
            if f["flags"] & 0x80:
                key = (t.get_regport(key) + t.eff_transpose) & 0xFF
            vel = f["vel"]
            if vel >= 0x80:
                vel = t.get_regport(vel - 0x80) & 0xFF
            voice = f["voice"]
            if voice == 0:
                gate = f["gate"]
                if gate >= 0x80:
                    gate = t.get_regport(gate - 0x80) & 0xFF
                dur = f["dur"]
                if f["dur_bytes"] == 1 and dur >= 0x80:
                    dur = t.get_regport(dur - 0x80)
                self.note_on(t, 0, key, vel, max(1, dur * gate // 100) if dur else None)
                t.wait = dur if dur else -1
                return 1
            if f["voice_from_reg"]:
                voice = t.get_regport(voice - 1) & 0xFF
                if voice >= 8:
                    return 1
            self.note_on(t, voice, key, vel, None)
            return 0
        if ins.kind == "wait":
            t.wait = f["ticks"]
            return 1
        if ins.kind == "noteoff":
            self.note_off(t, f["voice"])
            return 0
        if ins.kind == "ramp":
            v = f["value"]
            if v is not None:
                self.emit(t.path, "ramp", f["slot"], v, f["time"] or 0)
            else:
                self.warn("ramp value from a register (not exported)")
            return 0
        if ins.kind == "reg":
            self.reg_op(t, f)
            return 0
        cmd = ins.cmd
        a = lambda i: self.arg(t, ins, i)
        if cmd in (0xC1, 0xC2):
            b = a(0)
            owner = t if cmd == 0xC1 else t.parent
            if owner is None:
                return 0
            idx = b & 0xF
            mode = b >> 6
            if b & 0x20:
                idx = t.get(idx) & 0xF
                mode = 4
            if owner.children[idx] is not None:
                self.close(owner.children[idx])
            owner.children[idx] = SimTrack(self, owner, idx, a(1), mode)
            self.emit(owner.children[idx].path, "open", a(1))
        elif cmd == 0xC3:
            t.stack.append(t.pc)
            t.loops.append(0)
            self.jump(t, ins, a(0))
        elif cmd in (0xC4, 0xC8):
            if t.condition(f["cond"]):
                target = self.resolve_target(t, ins)
                if cmd == 0xC4:
                    t.stack.append(t.pc)
                    t.loops.append(0)
                self.jump(t, ins, target)
        elif cmd == 0xC5 or cmd == 0xC6:
            if cmd == 0xC5 or t.condition(a(0)):
                if not t.stack:
                    self.warn("return with an empty stack")
                    return 3
                t.pc = t.stack.pop()
                t.loops.pop()
        elif cmd == 0xC9:
            t.stack.append(t.pc)
            t.loops.append(a(0))
        elif cmd == 0xCA:
            if t.stack:
                n = t.loops[-1]
                if n:
                    n -= 1
                if n == 0:
                    t.stack.pop()
                    t.loops.pop()
                else:
                    t.loops[-1] = n
                    t.pc = t.stack[-1]
        elif cmd == 0xCB:
            p = t.ports[a(0) & 0xF]
            p[0] = 0
            t.put(ins.args[1][1], p[2])
        elif cmd == 0xCC:
            p = t.ports[a(0) & 0xF]
            p[2] = a(1) & 0xFFFF
            p[1] = 1
        elif cmd == 0xCD:
            t.put(3, t.ports[a(0) & 0xF][0])
        elif cmd == 0xCE:
            t.put(3, t.ports[a(0) & 0xF][1])
        elif cmd == 0xCF:
            t.wait = a(0)
            return 1 if t.wait else 0
        elif cmd == 0xD1:
            self.write_port(t.parent, a(0) & 0xF, a(1))
        elif cmd == 0xD2:
            self.write_port(t.children[(a(0) >> 4) & 0xF], a(0) & 0xF, a(1))
        elif cmd == 0xD9:
            t.transpose = a(0) & 0xFF
        elif cmd == 0xDA:
            c = t.children[a(0) & 0xF]
            if c is not None:
                self.close(c)
                t.children[a(0) & 0xF] = None
        elif cmd == 0xDF:
            n = a(0) & 7
            t.intr_enabled |= 1 << n
            t.intr_handlers[n] = a(1)
        elif cmd == 0xE0:
            t.intr_enabled &= ~(1 << (a(0) & 7))
        elif cmd == 0xE1:
            t.intr_busy = 0
        elif cmd == 0xE2:
            t.intr_busy = 1
        elif cmd == 0xE3:
            t.wait = t.saved_wait
            t.intr_busy = 0
            t.pc = t.saved_pc
            return 2
        elif cmd == 0xE4:
            t.timer_repeat = a(0)
            t.timer = t.timer_reload = a(1)
        elif cmd == 0xE7:
            t.regs[3] = 0
            self.emit(t.path, "callback", a(0))
        elif cmd == 0xE8:
            self.all_off(t)
        elif cmd == 0xEA:
            t.wait = a(0)
            return 1
        elif cmd == 0xEB:
            t.regs[8], t.regs[9], t.regs[10] = a(0), a(1), a(2)
        elif cmd == 0xFD or cmd == 0xFE:
            if cmd == 0xFD:
                t.tempo = a(0)
            else:
                t.timebase = a(0)
            if t.parent is None:
                self.emit(t.path, "tempo", t.tempo, t.timebase)
            else:
                t.own_tempo = True
                self.warn("tempo/timebase set on a child track")
        elif cmd == 0xFF:
            return 3
        elif cmd == 0xC7:
            self.warn("command C7 (target not determined)")
            return 3
        return 0

    def note_on(self, t, voice, key, vel, length):
        if voice in t.voices:
            self.note_off(t, voice)
        t.voices[voice] = key
        if length is not None:
            t.voice_end[voice] = self.tick + length
        self.note_count += 1
        self.emit(t.path, "on", key, vel, t.regs[6] >> 8, t.regs[6] & 0xFF, t.regs[7])

    def reg_op(self, t, f):
        """AudioSeqTrack_OpRegisterArith 0x801A5C20."""
        o = f["regop"]
        dst = f["dst"]
        kind, sv = f["src"]
        if kind == "reg":
            src = t.get(sv)
        else:
            src = sv
        cur = t.get(dst) if o not in (0, 0xA) else 0
        if o == 0:
            res = src
        elif o == 1:
            res = cur + (_s8(src) if kind == "u8" else src)
        elif o == 2:
            v = (_sx16(cur) * _sx16(src)) & 0xFFFFFFFF
            t.regs[4] = v >> 16
            t.regs[5] = v & 0xFFFF
            return
        elif o == 3:
            t.regs[3] = (cur - src) & 0xFFFF
            return
        elif o == 0xB:
            res = cur - src
        elif o in (0x10, 0x20):
            n = _s8(src) if kind == "u8" else _sx16(src)
            base = (cur & 0xFFFF) if o == 0x10 else _sx16(cur)
            res = (base >> min(-n, 31)) if n < 0 else (base << min(n, 31))
        elif o == 0x30:
            res = cur & src
        elif o == 0x40:
            res = cur | src
        elif o == 0x50:
            res = cur ^ src
        elif o == 0x60:
            res = -cur
        elif o == 0x90:
            self.warn("random value (taken as 0)")
            res = 0
        elif o == 0xA:
            base = t.get(f["base"])
            idx = _sx16(src)
            es = f["esize"]
            try:
                if es == 4:
                    res = self.data[base + idx]
                elif es == 5:
                    res = _u16(self.data, base + idx * 2)
                elif es == 6:
                    res = _u24(self.data, base + idx * 3)
                elif es == 7:
                    res = _u32(self.data, base + idx * 4)
                else:
                    res = _u32(self.data, base + idx)
            except (IndexError, struct.error):
                self.warn("table read outside the data")
                res = 0
            if 0x28 <= dst <= 0x2B:
                t.xregs[dst - 0x28] = res
                return
        else:
            return
        t.put(dst, res)

    # --- run ---------------------------------------------------------------
    def run(self):
        seen: Dict[tuple, int] = {}
        while True:
            self.active = False
            r = self.exec_track(self.root)
            if r == -2:
                break
            if r == -1:
                self.close(self.root)
                self.reason = "root track ended"
                break
            if self.active:
                # The run is periodic once the whole state after a tick
                # equals the state after an earlier tick.
                sig = self.root.signature()
                if sig in seen:
                    self.loop_start_tick = seen[sig]
                    self.reason = "state repeats (loop from tick %d)" % seen[sig]
                    self.close(self.root)
                    break
                seen[sig] = self.tick
            self.tick += 1
            if self.tick >= self.max_ticks:
                self.reason = "tick limit"
                self.close(self.root)
                break
        self.end_tick = self.tick
        return self


def write_midi(sim: Simulation, path: str) -> dict:
    """Write the events of a finished simulation as a format-1 MIDI file.

    One MIDI track per sequence track. Kept: notes (key after transpose,
    velocity, length), tempo and timebase, bank and program at each note
    (controller 0 and program change), volume / pan / effect-send ramps as
    controllers 7 / 10 / 91 set to the ramp target at the ramp start, pitch
    ramps as pitch bend with the range of register 7 sent as bend
    sensitivity. See docs/format_audio_seq.md for what is dropped.
    """
    # ticks per quarter note of the file: the timebase most ticks run under
    span = Counter()
    tb, last = 48, 0
    for tick, _, _, kind, v in sim.events:
        if kind == "tempo":
            span[tb] += tick - last
            tb, last = v[1], tick
    span[tb] += sim.end_tick - last + 1
    ppq = max(1, min(span.most_common(1)[0][0], 0x7FFF))
    paths = []
    for _, _, p, kind, _ in sim.events:
        if p not in paths and kind != "tempo":
            paths.append(p)
    chan_of: Dict[str, int] = {}
    free = [c for c in range(16) if c != 9]

    def chan(p):
        if p not in chan_of:
            chan_of[p] = free[len(chan_of) % len(free)]
        return chan_of[p]

    tracks: Dict[str, List[tuple]] = {p: [] for p in paths}
    conductor: List[tuple] = []
    state: Dict[str, dict] = {}
    sounding: Dict[tuple, List[int]] = defaultdict(list)
    stats = Counter()
    # before the first tempo command: tempo 120, timebase 48
    conductor.append((0, -1, b"\xFF\x51\x03" + (500000 * 48 // ppq).to_bytes(3, "big")))
    for tick, seq, p, kind, v in sim.events:
        if kind == "tempo":
            tempo, tb = v
            bpm = tempo * tb / ppq
            us = int(round(60000000 / bpm)) if bpm > 0 else 0xFFFFFF
            us = max(1, min(us, 0xFFFFFF))
            conductor.append((tick, seq, b"\xFF\x51\x03" + us.to_bytes(3, "big")))
            stats["tempo"] += 1
            continue
        ev = tracks[p]
        st = state.setdefault(p, {"prog": None, "range": None})
        if kind == "on":
            key, vel, bank, prog, bend_range = v
            ch = 9 if 228 <= prog < 240 else chan(p)
            if (bank, prog) != st["prog"]:
                st["prog"] = (bank, prog)
                text = ("bank %d program %d" % (bank, prog)).encode()
                ev.append((tick, seq, b"\xFF\x01" + bytes([len(text)]) + text))
                if prog < 128:
                    ev.append((tick, seq, bytes([0xB0 | ch, 0, bank & 0x7F])))
                    ev.append((tick, seq, bytes([0xC0 | ch, prog])))
                stats["program"] += 1
            if bend_range != st["range"]:
                st["range"] = bend_range
                c = chan(p)
                for cc, val in ((101, 0), (100, 0), (6, min(bend_range, 127))):
                    ev.append((tick, seq, bytes([0xB0 | c, cc, val])))
            if key > 127:
                stats["key_clipped"] += 1
            ev.append((tick, seq, bytes([0x90 | ch, min(key, 127), max(1, min(vel, 127))])))
            sounding[(p, key)].append(ch)
            stats["note_on"] += 1
        elif kind == "off":
            lst = sounding[(p, v[0])]
            ch = lst.pop(0) if lst else chan(p)
            ev.append((tick, seq, bytes([0x80 | ch, min(v[0], 127), 0])))
            stats["note_off"] += 1
        elif kind == "ramp":
            slot, val, _time = v
            ch = chan(p)
            if slot in (0, 2, 3):
                cc = {0: 7, 2: 91, 3: 10}[slot]
                ev.append((tick, seq, bytes([0xB0 | ch, cc, max(0, min(val >> 8, 127))])))
                stats["controller"] += 1
            elif slot == 1:
                b = max(0, min(val + 8192, 16383))
                ev.append((tick, seq, bytes([0xE0 | ch, b & 0x7F, b >> 7])))
                stats["pitch_bend"] += 1
            else:
                stats["ramp_dropped"] += 1
        elif kind == "open":
            text = ("%s opened at %06X" % (p, v[0])).encode()
            ev.append((tick, seq, b"\xFF\x01" + bytes([len(text)]) + text))
    if sim.loop_start_tick is not None:
        conductor.append((sim.loop_start_tick, -2, b"\xFF\x06\x0Aloop start"))

    def vlq(n):
        out = [n & 0x7F]
        n >>= 7
        while n:
            out.append(0x80 | (n & 0x7F))
            n >>= 7
        return bytes(reversed(out))

    def chunk(name, events):
        body = bytearray()
        nm = name.encode()
        body += b"\x00\xFF\x03" + bytes([len(nm)]) + nm
        last = 0
        for tick, _, data in sorted(events, key=lambda e: (e[0], e[1])):
            body += vlq(tick - last) + data
            last = tick
        body += vlq(max(0, sim.end_tick - last)) + b"\xFF\x2F\x00"
        return b"MTrk" + struct.pack(">I", len(body)) + bytes(body)

    out = b"MThd" + struct.pack(">IHHH", 6, 1, 1 + len(paths), ppq)
    out += chunk("tempo", conductor)
    for p in paths:
        out += chunk(p, tracks[p])
    Path(path).write_bytes(out)
    stats["tracks"] = len(paths)
    stats["ppq"] = ppq
    return stats


def simulated_seconds(sim: Simulation) -> float:
    """Play time: ticks per second = tempo * timebase / 60 (AudioSeqTrack_UpdateTempo)."""
    tempo, tb = 120, 48
    t_prev = 0
    secs = 0.0
    for tick, _, _, kind, v in sim.events:
        if kind == "tempo":
            secs += (tick - t_prev) * 60.0 / (tempo * tb) if tempo * tb else 0
            t_prev = tick
            tempo, tb = v
    secs += (sim.end_tick - t_prev) * 60.0 / (tempo * tb) if tempo * tb else 0
    return secs


# ---------------------------------------------------------------------------
# reports


def load(aaf_path: str, arc_path: str):
    aaf = Path(aaf_path).read_bytes()
    arc = Path(arc_path).read_bytes()
    chunks = find_init_chunks(aaf)
    if not chunks["barc"]:
        raise SystemExit("the init file has no sequence archive index (command id 4)")
    barc = parse_barc(aaf, chunks["barc"][0][0])
    table = None
    if chunks["sound_table"]:
        table = parse_sound_table(aaf, *chunks["sound_table"])
    return aaf, arc, barc, table


def distinct_entries(barc: dict) -> List[dict]:
    return [e for e in barc["entries"] if e["alias"] == 0xFFFF]


def cmd_list(barc, arc):
    print("index chunk at 0x%X: %d entries, archive file '%s' (%d bytes)" % (
        barc["offset"], barc["count"], barc["archive_name"], len(arc)))
    print("  idx name           alias   offset     size  word10 word14")
    for e in barc["entries"]:
        alias = "-" if e["alias"] == 0xFFFF else "->%d" % e["alias"]
        print("  %3d %-14s %-6s %06X %8X  %6d %6d" % (e["index"], e["name"], alias, e["offset"],
                                                    e["size"], e["word10"], e["word14"]))


def cmd_extract(barc, arc, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for e in distinct_entries(barc):
        (out / ("%02d_%s" % (e["index"], e["name"]))).write_bytes(
            arc[e["offset"]:e["offset"] + e["size"]])
        n += 1
    print("wrote %d files to %s (alias entries share the data of another entry)" % (n, out))


def cmd_dump(barc, arc, spec):
    idx = find_entry(barc, spec)
    e = resolve_entry(barc, idx)
    data = arc[e["offset"]:e["offset"] + e["size"]]
    w = walk_sequence(data)
    print("; entry %d %s%s, %d bytes" % (idx, barc["entries"][idx]["name"],
                                        "" if e["index"] == idx else " (data of entry %d)" % e["index"],
                                        len(data)))
    unreached = {u["start"]: u for u in classify_unreached(w)}
    items = []
    for pc, ins in w.code.items():
        items.append((pc, 0, ins))
    for tb, lst in w.tables.items():
        for i, v in enumerate(lst):
            items.append((tb + 3 * i, 1, (tb, i, v)))
    for a, u in unreached.items():
        items.append((a, 2, u))
    for off, kinds in w.data_refs.items():
        items.append((off, 3, kinds))
    inside = set(w.overlaps)     # commands that start inside another reached command
    for pc, order, it in sorted(items, key=lambda x: (x[0], x[1])):
        if order == 0:
            if pc in w.labels:
                print("%06X:                          ; %s" % (pc, ", ".join(sorted(w.labels[pc]))))
            raw = data[pc:pc + it.size].hex()
            if len(raw) > 22:
                raw = raw[:20] + ".."
            print("  %06X  %-22s  %s%s" % (pc, raw, it.text,
                                           "   ; starts inside another command" if pc in inside else ""))
        elif order == 1:
            tb, i, v = it
            if i == 0:
                print("%06X:                          ; call table, %d entries" % (tb, len(w.tables[tb])))
            print("  %06X  %-22s  [%d] @%06X" % (pc, data[pc:pc + 3].hex(), i, v))
        elif order == 2:
            print("%06X:                          ; NOT REACHED, %d bytes, %s" % (
                pc, it["end"] - it["start"], it["kind"]))
            for ins in it["ins"]:
                raw = data[ins.pc:ins.pc + ins.size].hex()
                if len(raw) > 22:
                    raw = raw[:20] + ".."
                print("  %06X  %-22s  ? %s" % (ins.pc, raw, ins.text))
            if not it["ins"]:
                print("  %06X  %s%s" % (pc, data[pc:min(it["end"], pc + 16)].hex(),
                                       ".." if it["end"] - pc > 16 else ""))
        else:
            print("%06X:                          ; data: %s" % (pc, ", ".join(sorted(it))))
            if "env" in it:
                p = pc
                while p + ENV_ROW <= len(data):
                    mode, time, value = _s16(data, p), _s16(data, p + 2), _s16(data, p + 4)
                    print("  %06X  %-22s  row mode=%d time=%d value=%d" % (
                        p, data[p:p + 6].hex(), mode, time, value))
                    p += ENV_ROW
                    if mode > 12:
                        break
    pad = w.tail_padding()
    if pad:
        print("%06X:                          ; %d zero bytes to the end" % (len(data) - pad, pad))


def check_entry(data: bytes) -> dict:
    w = walk_sequence(data)
    un = classify_unreached(w)
    res = {
        "size": len(data), "code": w.covered(COV_CODE), "table": w.covered(COV_TABLE),
        "data": w.covered(COV_DATA), "padding": w.tail_padding(),
        "unreached": sum(u["end"] - u["start"] for u in un),
        "unreached_ranges": un, "unknown": w.unknown, "past_end": w.past_end,
        "bad_targets": w.bad_targets, "overlaps": w.overlaps, "unresolved": w.unresolved,
        "walk": w,
    }
    res["by_kind"] = Counter()
    for u in un:
        res["by_kind"][u["kind"]] += u["end"] - u["start"]
    return res


def cmd_check(barc, arc, verbose=False) -> int:
    tot = Counter()
    bad = 0
    print("  idx name            size   code  table data  pad  unreached (terminators/commands/zero/undecoded)")
    for e in distinct_entries(barc):
        data = arc[e["offset"]:e["offset"] + e["size"]]
        r = check_entry(data)
        k = r["by_kind"]
        problems = []
        if r["unknown"]:
            problems.append("unknown commands at " + ",".join("%X" % x for x in r["unknown"][:8]))
        if r["past_end"]:
            problems.append("reads past the end at " + ",".join("%X" % x for x in r["past_end"][:8]))
        if r["bad_targets"]:
            problems.append("targets outside the file: " + ",".join(
                "%s %X" % x for x in r["bad_targets"][:8]))
        if r["unresolved"]:
            problems.append("register targets at " + ",".join("%X" % x for x in r["unresolved"][:8]))
        notes = []
        if r["overlaps"]:
            notes.append("commands decoded at an offset inside another command: " + ",".join(
                "%X" % x for x in r["overlaps"][:8]))
        print("  %3d %-14s %6X %6X %5X %4X %4X  %5X (%X/%X/%X/%X)" % (
            e["index"], e["name"], r["size"], r["code"], r["table"], r["data"], r["padding"],
            r["unreached"], k["terminators"], k["commands"], k["zero"], k["undecoded"]))
        for p in problems:
            print("      PROBLEM: " + p)
            bad += 1
        for p in notes:
            print("      note: " + p)
        if verbose:
            for u in r["unreached_ranges"]:
                print("      unreached %06X..%06X %s" % (u["start"], u["end"], u["kind"]))
        assert r["code"] + r["table"] + r["data"] + r["padding"] + r["unreached"] == r["size"]
        for key in ("size", "code", "table", "data", "padding", "unreached"):
            tot[key] += r[key]
        for key in ("terminators", "commands", "zero", "undecoded"):
            tot["u_" + key] += k[key]
        tot["unknown"] += len(r["unknown"])
        tot["past_end"] += len(r["past_end"])
        tot["overlaps"] += len(r["overlaps"])
        tot["sequences"] += 1
        tot["commands_decoded"] += len(r["walk"].code)
    covered = sum(e["size"] for e in distinct_entries(barc))
    print("total: %d sequences, %d bytes (archive file %d bytes)" % (tot["sequences"], tot["size"], len(arc)))
    print("  reached as commands   %7d bytes (%d commands)" % (tot["code"], tot["commands_decoded"]))
    print("  call tables           %7d" % tot["table"])
    print("  referenced data       %7d" % tot["data"])
    print("  zero padding at ends  %7d" % tot["padding"])
    print("  not reached           %7d  = terminators %d + commands %d + zero %d + undecoded %d" % (
        tot["unreached"], tot["u_terminators"], tot["u_commands"], tot["u_zero"], tot["u_undecoded"]))
    print("  unknown commands %d, reads past the end %d, overlapping decodes %d" % (
        tot["unknown"], tot["past_end"], tot["overlaps"]))
    if covered != len(arc):
        print("  note: entries cover %d of %d archive bytes" % (covered, len(arc)))
    return bad


def cmd_stats(barc, arc):
    total = Counter()
    for e in distinct_entries(barc):
        data = arc[e["offset"]:e["offset"] + e["size"]]
        w = walk_sequence(data)
        ops = Counter()
        for ins in w.code.values():
            ops[_stat_name(ins)] += 1
        total.update(ops)
        pairs = trace_programs(w)
        tracks = sum(1 for lab in w.labels.values() if "track" in lab)
        print("%3d %-14s tracks opened at %d offsets, %d commands" % (
            e["index"], e["name"], tracks, len(w.code)))
        if len(pairs) > 40:
            banks = sorted({b for b, _ in pairs if b is not None})
            print("      %d bank/program pairs; banks %s" % (len(pairs), banks))
            for b in banks:
                progs = sorted({p for bb, p in pairs if bb == b and p is not None})
                print("      bank %d programs: %s" % (b, " ".join(map(str, progs))))
            if any(b is None or p is None for b, p in pairs):
                print("      some notes play with a bank or program set from a register")
        else:
            print("      bank:program (note commands): " + "  ".join(
                "%s:%s (%d)" % ("?" if b is None else b, "?" if p is None else p, n)
                for (b, p), n in sorted(pairs.items(), key=lambda x: (str(x[0][0]), str(x[0][1])))))
        print("      commands: " + " ".join("%s:%d" % kv for kv in sorted(ops.items())))
    print("all sequences: " + " ".join("%s:%d" % kv for kv in sorted(total.items())))
    used = {k.split("=")[0] for k in total}
    unused = ["%02X %s" % (c, n) for c, (n, _) in sorted(COMMANDS.items()) if "%02X" % c not in used]
    print("commands C0..FF with a handler that no reached code uses: " + ", ".join(unused))


def _stat_name(ins: Ins) -> str:
    if ins.kind == "cmd" and ins.cmd is not None:
        return "%02X=%s" % (ins.cmd, ins.name) if ins.op >= 0xC0 else "%02X=%s(regargs)" % (
            ins.cmd, ins.name)
    if ins.kind == "ramp":
        return "%02X=ramp" % ins.op
    if ins.kind == "reg":
        return "%02X=%s" % (ins.op, ins.name)
    if ins.kind == "note":
        return ins.name
    return "%02X=%s" % (ins.op, ins.name)


def se_tables(data: bytes) -> List[dict]:
    """Call tables of the sound-effect sequence, in file order.

    Each is the table of a `call_if always table @T [r04]` command; the
    entries are subroutines that open the tracks of one sound effect.
    """
    w = walk_sequence(data)
    out = []
    for tb in sorted(w.tables):
        lst = w.tables[tb]
        out.append({"offset": tb, "count": len(lst), "targets": lst,
                    "distinct": len(set(lst)),
                    "ends_at_first_target": bool(lst) and tb + 3 * len(lst) == min(lst)})
    return out


def cmd_sounds(barc, arc, table):
    if table is None:
        print("the init file has no sound table (command id 1)")
        return
    print("sound table at 0x%X, %d bytes: enable flags %s, byte3 %d, %d entries" % (
        table["offset"], table["size"], table["flags"], table["byte3"], table["total"]))
    for c, cat in enumerate(table["categories"]):
        if cat["count"]:
            what = "sound effects" if c < 16 else ("sequences" if c == CAT_SEQUENCE else "streams")
            print("  category %2d (%s): %d entries from %d" % (c, what, cat["count"], cat["first"]))
    print("sequence sounds (id 0x80000000 | n uses archive entry n):")
    print("    n name            flags     prio slot remap pitch volume fx")
    seq = table["categories"][CAT_SEQUENCE]["entries"]
    for n, s in enumerate(seq):
        name = barc["entries"][n]["name"] if n < barc["count"] else "(no archive entry)"
        print("  %3d %-14s %08X %4d %4d %5d %5.2f %4d %3d" % (
            n, name, s["flags"], s["priority"], s["slot"], s["remap"], s["pitch"], s["volume"], s["fx"]))
    data = entry_data(barc, arc, 0)
    print("call tables of entry 0 (%s):" % barc["entries"][0]["name"])
    cats = [c for c in range(16) if table["categories"][c]["count"]]
    for i, t in enumerate(se_tables(data)):
        cat = cats[i] if i < len(cats) else None
        ncat = table["categories"][cat]["count"] if cat is not None else 0
        print("  table @%06X: %d entries, %d distinct targets; sound-effect category %s has %d sounds" % (
            t["offset"], t["count"], t["distinct"], cat, ncat))


def cmd_midi(barc, arc, spec, out_path, ports, max_ticks):
    idx = find_entry(barc, spec)
    data = entry_data(barc, arc, idx)
    sim = Simulation(data, ports, max_ticks).run()
    stats = write_midi(sim, out_path)
    print("entry %d %s: %d ticks, about %.1f s, stopped: %s" % (
        idx, barc["entries"][idx]["name"], sim.end_tick, simulated_seconds(sim), sim.reason))
    print("  wrote %s: %d tracks, %d ticks per quarter note, %d notes, %d tempo events" % (
        out_path, stats["tracks"], stats["ppq"], stats["note_on"], stats["tempo"]))
    print("  controllers %d, pitch bends %d, ramps not exported %d" % (
        stats["controller"], stats["pitch_bend"], stats["ramp_dropped"]))
    for wtxt, n in sorted(sim.warnings.items()):
        print("  note: %s (%d times)" % (wtxt, n))


def main(argv: List[str]) -> int:
    if len(argv) < 3 or argv[1].startswith("-"):
        print(__doc__)
        return 2
    aaf, arc, barc, table = load(argv[1], argv[2])
    opts = argv[3:]
    if not opts or opts[0] == "--list":
        cmd_list(barc, arc)
    elif opts[0] == "--extract" and len(opts) == 2:
        cmd_extract(barc, arc, opts[1])
    elif opts[0] == "--dump" and len(opts) == 2:
        cmd_dump(barc, arc, opts[1])
    elif opts[0] == "--check":
        return 1 if cmd_check(barc, arc, "-v" in opts[1:]) else 0
    elif opts[0] == "--stats":
        cmd_stats(barc, arc)
    elif opts[0] == "--sounds":
        cmd_sounds(barc, arc, table)
    elif opts[0] == "--midi" and len(opts) >= 3:
        ports = {}
        max_ticks = 400000
        i = 3
        while i < len(opts):
            if opts[i] == "--port" and i + 1 < len(opts):
                p, v = opts[i + 1].split("=")
                ports[int(p, 0)] = int(v, 0)
                i += 2
            elif opts[i] == "--max-ticks" and i + 1 < len(opts):
                max_ticks = int(opts[i + 1], 0)
                i += 2
            else:
                print(__doc__)
                return 2
        cmd_midi(barc, arc, opts[1], opts[2], ports, max_ticks)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except BrokenPipeError:
        sys.exit(0)
