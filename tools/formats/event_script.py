#!/usr/bin/env python3
"""Event script lister for Event/eventNN.szp (text/*.txt + message/*.csv).

The grammar below is the one the interpreter in main.dol accepts. It was
derived from the code (see docs/event_scripts.md), not from the scripts.

  * The tag table is 131 32-byte names at 0x80339C6C. A tag's number is its
    index; the interpreter (fn_8006385C) dispatches through the 131-entry
    jump table at 0x8033AEB0, and ACTOR sub-tags (fn_80062EE8) through the
    jump table at 0x8033ACE4 (indices 8..122).
  * The interpreter skips bytes up to the next '<', copies the name up to
    '>', and looks it up with strcmp (exact, case-sensitive). Everything
    outside a tag and its arguments is never looked at: comments, Japanese
    notes, separator lines and lines whose '<' was deleted are all skipped.
    An unknown name does nothing.
  * Integer argument: one byte is skipped (normally '('), bytes up to the
    next ')' are passed to atoi, and the ')' is skipped.
  * String argument: one byte is skipped (normally '"'), bytes up to the
    next '"' are copied, and the closing '"' is skipped.
  * <ACTOR>"name" is followed (after skipping to the next '<') by one
    sub-tag that acts on that actor.
  * Jumps search forward from the current position for <CASE>"label".
  * <SPEAK>(n) shows line n (0-based) of the message file; lines end in
    CR LF, a bare LF is a line break inside a message, and <...>(c) inside a
    message sets text colour c.

Usage:
  event_script.py list FILE [--messages] [--skipped]
  event_script.py stats FILE_OR_DIR...
  event_script.py check FILE_OR_DIR...

FILE may be an event .szp archive or a decompressed script .txt (for .txt,
--csv gives the message file). The archive's first file in text/ and in
message/ is used, as the game does.
"""

import argparse
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rarc  # noqa: E402

# Argument kinds:
#   i  integer "(n)"            s  string "\"x\""
#   T  rest of the line (SAY)   C  ("label"(msg))... until the next '<'
#   S  strings while the next byte is '"'
#   I  up to five integers while the next byte is '('
#   .  no-op here: arguments are not read (the main loop skips them)
#   A  ACTOR: string then one sub-tag
# Each entry: (name, main handler, main args, actor handler, actor args).
# A handler of 0x80065D78 (main) or 0x80063668 (actor) is the shared
# "do nothing" exit.
NOP_MAIN = 0x80065D78
NOP_ACTOR = 0x80063668
TAGS: List[Tuple[str, int, str, int, str]] = [
    ("WINDOW", 0x80063CF0, "i", 0, ""),
    ("SAY", 0x80063D50, "T", 0, ""),
    ("SPEAK", 0x80063D78, "i", 0, ""),
    ("COLOR", 0x80063DFC, "i", 0, ""),
    ("CLOSEWINDOW", 0x80063E74, "i", 0, ""),
    ("WAIT", 0x80063ED4, "i", 0, ""),
    ("LUIGISTOP", 0x80063F3C, "", 0, ""),
    ("LUIGIFREE", 0x80063F74, "", 0, ""),
    ("HP", 0x80063FF8, "i", 0x8006364C, "i"),
    ("HPMAX", 0x80064070, "i", NOP_ACTOR, "."),
    ("CAMERA", 0x800640E8, "s", NOP_ACTOR, "."),
    ("CAMERAWAIT", 0x800641C8, "", NOP_ACTOR, "."),
    ("FLAGON", 0x800641D4, "i", NOP_ACTOR, "."),
    ("FLAGOFF", 0x80064214, "i", NOP_ACTOR, "."),
    ("CHECKFLAG", 0x80064254, "iss", NOP_ACTOR, "."),
    ("CASE", NOP_MAIN, ".", NOP_ACTOR, "."),
    ("ACTOR", 0x80064310, "A", NOP_ACTOR, "."),
    ("ACT", NOP_MAIN, ".", 0x80063034, "s"),
    ("LOOK", NOP_MAIN, ".", 0x800630A8, "s"),
    ("PATH", NOP_MAIN, ".", 0x8006315C, "s"),
    ("STOP", NOP_MAIN, ".", 0x80063218, ""),
    ("FREE", NOP_MAIN, ".", 0x80063238, ""),
    ("SE", 0x8006431C, "i", 0x800635DC, "i"),
    ("LEVSE", 0x80064384, "i", NOP_ACTOR, "."),
    ("LEVSTOP", 0x800643EC, "i", NOP_ACTOR, "."),
    ("BGM", 0x80064454, "i", NOP_ACTOR, "."),
    ("BGMSTOP", 0x800644BC, "", NOP_ACTOR, "."),
    ("KEYLOCK", 0x800644C8, "i", NOP_ACTOR, "."),
    ("KEYUNLOCK", 0x80064530, "i", NOP_ACTOR, "."),
    ("LIGHT", 0x800645A0, "i", NOP_ACTOR, "."),
    ("WARP", 0x80064768, "i", NOP_ACTOR, "."),
    ("POS", NOP_MAIN, ".", 0x80063318, "iii"),
    ("EVENTWAIT", 0x800648C8, "i", NOP_ACTOR, "."),
    ("ANYKEY", 0x8006496C, "", NOP_ACTOR, "."),
    ("CHOICE", 0x80064978, "C", NOP_ACTOR, "."),
    ("GCAMERA", 0x80064158, "s", NOP_ACTOR, "."),
    ("CAMERAEND", 0x800649DC, "", NOP_ACTOR, "."),
    ("COLON", NOP_MAIN, ".", 0x80063274, ""),
    ("COLOFF", NOP_MAIN, ".", 0x80063284, ""),
    ("ALPHA", NOP_MAIN, ".", 0x80063294, "i"),
    ("SHADOWON", NOP_MAIN, ".", 0x800632B8, ""),
    ("SHADOWOFF", NOP_MAIN, ".", 0x800632C8, ""),
    ("PATHLIGHT", 0x80064680, "s", NOP_ACTOR, "."),
    ("GPATHLIGHT", 0x800646F0, "s", NOP_ACTOR, "."),
    ("RAMDOMJMP", 0x800649E4, "S", NOP_ACTOR, "."),
    ("BODYON", NOP_MAIN, ".", 0x800632F8, ""),
    ("BODYOFF", NOP_MAIN, ".", 0x80063308, ""),
    ("CLEARCOUNT", 0x80064A70, "", NOP_ACTOR, "."),
    ("COUNTUP", 0x80064A7C, "", NOP_ACTOR, "."),
    ("COUNTJMP", 0x80064A8C, "S", NOP_ACTOR, "."),
    ("FRAMESTART", 0x80064BA8, "", NOP_ACTOR, "."),
    ("FRAMEEND", 0x80064BB4, "", NOP_ACTOR, "."),
    ("SETCLEANER", NOP_MAIN, ".", 0x800634B4, "ss"),
    ("BEAM", NOP_MAIN, ".", 0x800635B4, ""),
    ("BEAMON", NOP_MAIN, ".", NOP_ACTOR, "."),
    ("BEAMOFF", NOP_MAIN, ".", NOP_ACTOR, "."),
    ("BEAMCUT", NOP_MAIN, ".", 0x800635CC, ""),
    ("PATHLIGHTEND", 0x80064760, "", NOP_ACTOR, "."),
    ("REPLACE", 0x80064BC0, "", NOP_ACTOR, "."),
    ("EFFECT", 0x80064BC8, "ss", NOP_ACTOR, "."),
    ("TITLE", 0x800648A4, "", NOP_ACTOR, "."),
    ("FULLSCREEN", 0x80064C9C, "", NOP_ACTOR, "."),
    ("NORMALSCREEN", 0x80064CA4, "", NOP_ACTOR, "."),
    ("MASKON", NOP_MAIN, ".", 0x800632D8, ""),
    ("MASKOFF", NOP_MAIN, ".", 0x800632E8, ""),
    ("WEAPON", 0x80064CAC, "", NOP_ACTOR, "."),
    ("NOWEAPON", 0x80064CC0, "", NOP_ACTOR, "."),
    ("LUIGELTON", 0x80064CFC, "", NOP_ACTOR, "."),
    ("LUIGELTOFF", 0x80064D10, "", NOP_ACTOR, "."),
    ("GHOSTTOTAL", 0x80064D24, "iss", NOP_ACTOR, "."),
    ("PDEMO", 0x80064EC0, "s", NOP_ACTOR, "."),
    ("OPENING", 0x800648BC, "", NOP_ACTOR, "."),
    ("CAMTARGET", 0x80064F30, "si", NOP_ACTOR, "."),
    ("GHOSTRESET", 0x80065218, "", NOP_ACTOR, "."),
    ("GENON", 0x8006522C, "s", NOP_ACTOR, "."),
    ("GENOFF", 0x8006529C, "s", NOP_ACTOR, "."),
    ("PLIGHT", 0x80064608, "i", NOP_ACTOR, "."),
    ("HLIGHTON", 0x80064CD4, "", NOP_ACTOR, "."),
    ("HLIGHTOFF", 0x80064CE8, "", NOP_ACTOR, "."),
    ("ALLSTOP", 0x80065308, "", NOP_ACTOR, "."),
    ("ALLSTART", 0x80065310, "", NOP_ACTOR, "."),
    ("TIMESTOP", 0x80065328, "", NOP_ACTOR, "."),
    ("TIMEACTIVE", 0x80065334, "", NOP_ACTOR, "."),
    ("ACTIVE", NOP_MAIN, ".", 0x80063258, ""),
    ("COUNTJMP2", 0x80064B24, "iS", NOP_ACTOR, "."),
    ("DISPOFF", NOP_MAIN, ".", 0x800631F8, ""),
    ("DISPON", NOP_MAIN, ".", 0x80063208, ""),
    ("ACCOUNT", 0x80065340, "", NOP_ACTOR, "."),
    ("SETLUIGI", 0x80065348, "i", NOP_ACTOR, "."),
    ("ALLNOCONTROL", 0x80065318, "", NOP_ACTOR, "."),
    ("ALLCONTROL", 0x80065320, "", NOP_ACTOR, "."),
    ("WARPMOVE", 0x800647D4, "i", NOP_ACTOR, "."),
    ("KILL", NOP_MAIN, ".", 0x80063660, ""),
    ("THUNDERN", 0x800653B0, "iii", NOP_ACTOR, "."),
    ("MENUON", 0x8006577C, "", NOP_ACTOR, "."),
    ("MENUOFF", 0x80065770, "", NOP_ACTOR, "."),
    ("WIPEKIND", 0x80065788, "i", NOP_ACTOR, "."),
    ("CAMENDFAST", 0x80065858, "", NOP_ACTOR, "."),
    ("LLIGHTON", 0x80065860, "", NOP_ACTOR, "."),
    ("LLIGHTOFF", 0x80065874, "", NOP_ACTOR, "."),
    ("SAVE", 0x80065888, "", NOP_ACTOR, "."),
    ("NECKOFF", 0x800658B0, "", NOP_ACTOR, "."),
    ("NECKON", 0x800658C4, "", NOP_ACTOR, "."),
    ("CAMTARGET2", 0x800650A4, "si", NOP_ACTOR, "."),
    ("CHECKTELESA", 0x800658D8, "I", NOP_ACTOR, "."),
    ("ENDING", 0x800648B0, "", NOP_ACTOR, "."),
    ("WIPETIME", 0x800657F0, "i", NOP_ACTOR, "."),
    ("GALLERY", 0x8006596C, "", NOP_ACTOR, "."),
    ("CONTEXP", 0x80065980, "", NOP_ACTOR, "."),
    ("LUIGISTOP2", 0x80063F8C, "", NOP_ACTOR, "."),
    ("LUIGIFREE2", 0x80063FE4, "", NOP_ACTOR, "."),
    ("OVERLAP", 0x80065990, "", NOP_ACTOR, "."),
    ("CAMMODEON", 0x8006599C, "i", NOP_ACTOR, "."),
    ("CAMMODEOFF", 0x80065A04, "i", NOP_ACTOR, "."),
    ("ENDLESS", 0x80065A6C, "", NOP_ACTOR, "."),
    ("CAMSHAKE", 0x80065A78, "", NOP_ACTOR, "."),
    ("FORCEMOVE", 0x80065A8C, "iiii", NOP_ACTOR, "."),
    ("TURNOFF", 0x80065C74, "", NOP_ACTOR, "."),
    ("TURNON", 0x80065C80, "", NOP_ACTOR, "."),
    ("HSAVE", 0x8006589C, "", NOP_ACTOR, "."),
    ("TIMERSTOP", 0x80065C8C, "i", NOP_ACTOR, "."),
    ("THUNDERN2", 0x80065558, "iiii", NOP_ACTOR, "."),
    ("ALPHAF", NOP_MAIN, ".", 0x800632A4, "i"),
    ("MANLIGHT", 0x80065D0C, "", 0, ""),
    ("GAMEBOYOFF", 0x80065D20, "", 0, ""),
    ("GAMEBOYON", 0x80065D34, "", 0, ""),
    ("CANCEL", 0x80065D48, "", 0, ""),
    ("LUIGISTOP3", 0x80063FC0, "", 0, ""),
    ("URALUIGI", 0x80065D54, "", 0, ""),
    ("OMOTELUIGI", 0x80065D60, "", 0, ""),
    ("END", 0x80065D6C, "", 0, ""),
]
INDEX: Dict[str, int] = {t[0]: i for i, t in enumerate(TAGS)}
JUMPS = ("CHECKFLAG", "GHOSTTOTAL", "RAMDOMJMP", "COUNTJMP", "COUNTJMP2")
CHOICE_JUMP = "CHOICE"


class ScriptError(Exception):
    pass


@dataclass
class Command:
    line: int                      # 1-based line of the '<'
    offset: int                    # byte offset of the '<'
    name: str
    args: List[object] = field(default_factory=list)
    actor: Optional[str] = None    # for ACTOR: the actor name
    sub: Optional["Command"] = None  # for ACTOR: the sub-tag
    note: str = ""                 # "unknown", "no-op", warnings
    skipped: bytes = b""           # bytes the main loop skipped before '<'
    skipped_line: int = 0          # line where the skipped bytes start

    @property
    def known(self) -> bool:
        return self.name in INDEX


class Reader:
    """Byte cursor with the interpreter's exact consumption rules."""

    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0

    def line(self, pos: int) -> int:
        return self.data.count(b"\n", 0, pos) + 1

    def peek(self) -> int:
        return self.data[self.pos] if self.pos < len(self.data) else -1

    def find(self, ch: bytes) -> int:
        i = self.data.find(ch, self.pos)
        if i < 0:
            raise ScriptError(f"no {ch!r} after offset {self.pos:#x} (the game would read past the buffer)")
        return i

    def tag(self) -> Tuple[int, str, bytes]:
        """Skip to the next '<' and read the name up to '>'."""
        lt = self.data.find(b"<", self.pos)
        if lt < 0:
            raise EOFError
        skipped = self.data[self.pos:lt]
        self.pos = lt + 1
        gt = self.find(b">")
        name = self.data[self.pos:gt].decode("shift_jis", errors="replace")
        self.pos = gt + 1
        return lt, name, skipped

    def _delimited(self, close: bytes, opener: int) -> Tuple[bytes, str]:
        warn = "" if self.peek() == opener else f"expected {chr(opener)!r}, got {bytes([max(self.peek(), 0)])!r}"
        self.pos += 1                              # the opener is skipped unread
        end = self.find(close)
        raw = self.data[self.pos:end]
        self.pos = end + 1
        return raw, warn

    def integer(self) -> Tuple[int, str]:
        raw, warn = self._delimited(b")", ord("("))
        return atoi(raw), warn

    def string(self) -> Tuple[str, str]:
        raw, warn = self._delimited(b'"', ord('"'))
        return raw.decode("shift_jis", errors="replace"), warn

    def rest_of_line(self) -> str:
        end = self.data.find(b"\n", self.pos)
        end = len(self.data) if end < 0 else end
        raw = self.data[self.pos:end]
        self.pos = end
        return raw.decode("shift_jis", errors="replace").rstrip("\r")


def atoi(raw: bytes) -> int:
    s = raw.strip()
    sign = 1
    if s[:1] in (b"-", b"+"):
        sign = -1 if s[:1] == b"-" else 1
        s = s[1:]
    digits = b""
    for c in s:
        if not 0x30 <= c <= 0x39:
            break
        digits += bytes([c])
    return sign * int(digits) if digits else 0


def read_args(r: Reader, kinds: str, cmd: Command) -> None:
    warns = []
    for k in kinds:
        if k == "i":
            v, w = r.integer()
            cmd.args.append(v)
            warns.append(w)
        elif k == "s":
            v, w = r.string()
            cmd.args.append(v)
            warns.append(w)
        elif k == "T":
            cmd.args.append(r.rest_of_line())
        elif k == "S":
            while r.peek() == 0x22:
                cmd.args.append(r.string()[0])
        elif k == "I":
            while r.peek() == 0x28 and len(cmd.args) < 5:
                cmd.args.append(r.integer()[0])
        elif k == "C":
            while r.peek() not in (0x3C, -1):
                label, w1 = r.string()
                msg, w2 = r.integer()
                cmd.args.append((label, msg))
                warns += [w1, w2]
        elif k == ".":
            cmd.note = "no-op here"
    warns = [w for w in warns if w]
    if warns:
        cmd.note = "; ".join(warns)


def parse(data: bytes) -> List[Command]:
    """List every command the interpreter would see, in file order."""
    r = Reader(data)
    out: List[Command] = []
    while True:
        try:
            lt, name, skipped = r.tag()
        except EOFError:
            break
        cmd = Command(r.line(lt), lt, name, skipped=skipped, skipped_line=r.line(lt - len(skipped)))
        out.append(cmd)
        if name not in INDEX:
            cmd.note = "unknown tag: ignored"
            continue
        _, _, kinds, _, _ = TAGS[INDEX[name]]
        if name == "CASE":
            # The main loop ignores CASE and skips its label as free text;
            # only jumps read it. Reading it here changes nothing unless a
            # label contained '<'.
            if r.peek() == 0x22 and data.find(b'"', r.pos + 1) > 0:
                cmd.args.append(r.string()[0])
            continue
        if kinds == "A":
            cmd.actor, w = r.string()
            if w:
                cmd.note = w
            try:
                slt, sname, sskip = r.tag()
            except EOFError:
                break
            sub = Command(r.line(slt), slt, sname, skipped=sskip)
            cmd.sub = sub
            if sname not in INDEX:
                sub.note = "unknown tag: ignored"
            else:
                i = INDEX[sname]
                akinds = TAGS[i][4]
                if not 8 <= i <= 122 or akinds == ".":
                    sub.note = "no-op after ACTOR"
                else:
                    read_args(r, akinds, sub)
            continue
        read_args(r, kinds, cmd)
    return out


def messages(csv: bytes) -> List[bytes]:
    """Message n is the text before the (n+1)-th CR; the LF after it is skipped."""
    return csv.split(b"\r\n")


def load(path: Path, csv: Optional[Path] = None) -> Tuple[bytes, Optional[bytes]]:
    data = path.read_bytes()
    if path.suffix.lower() == ".txt":
        return data, csv.read_bytes() if csv else None
    arc = rarc.Rarc(data)
    text = msg = None
    for p, e in arc.walk():
        parts = p.split("/")
        if len(parts) == 3 and parts[1] == "text" and text is None:
            text = arc.read(e)
        if len(parts) == 3 and parts[1] == "message" and msg is None:
            msg = arc.read(e)
    if text is None:
        raise ScriptError("archive has no text/ file")
    return text, msg


def fmt_arg(a: object) -> str:
    if isinstance(a, tuple):
        return f'"{a[0]}"({a[1]})'
    if isinstance(a, int):
        return f"({a})"
    return f'"{a}"'


def fmt(cmd: Command) -> str:
    s = f"<{cmd.name}>"
    if cmd.name == "SAY" and cmd.args:
        s += str(cmd.args[0])
    else:
        s += "".join(fmt_arg(a) for a in cmd.args)
    if cmd.actor is not None:
        s += f'"{cmd.actor}"'
        if cmd.sub is not None:
            s += " " + fmt(cmd.sub)
    if cmd.note:
        s += f"    ; {cmd.note}"
    return s


def iter_inputs(paths: Iterable[str]) -> Iterable[Path]:
    for p in map(Path, paths):
        if p.is_dir():
            yield from sorted(q for q in p.iterdir() if q.suffix.lower() in (".szp", ".txt"))
        else:
            yield p


def labels_check(cmds: List[Command]) -> List[str]:
    """Jump targets must have a <CASE>"label" later in the file."""
    problems = []
    for i, c in enumerate(cmds):
        if c.name in JUMPS:
            targets = [a for a in c.args if isinstance(a, str)]
        elif c.name == CHOICE_JUMP:
            targets = [a[0] for a in c.args]
        else:
            continue
        ahead = {d.args[0] for d in cmds[i + 1:] if d.name == "CASE" and d.args}
        for t in targets:
            if t not in ahead:
                problems.append(f"line {c.line}: <{c.name}> label \"{t}\" has no <CASE> after it")
    return problems


def cmd_list(args: argparse.Namespace) -> int:
    text, msg = load(Path(args.file), Path(args.csv) if args.csv else None)
    cmds = parse(text)
    msgs = messages(msg) if msg is not None else None
    for c in cmds:
        if args.skipped:
            sk = c.skipped.decode("shift_jis", errors="replace").split("\n")
            for k, ln in enumerate(sk):
                if ln.strip():
                    print(f"{c.skipped_line + k:5d}:  # {ln.strip()}")
        line = f"{c.line:5d}:  {fmt(c)}"
        if args.messages and msgs is not None and c.name == "SPEAK" and c.args:
            n = c.args[0]
            t = msgs[n].decode("ascii", errors="replace").replace("\n", "|") if 0 <= n < len(msgs) else "?"
            line += f"    => {t}"
        print(line)
    return 0


def collect(paths: Iterable[str]) -> Iterable[Tuple[Path, List[Command], List[str]]]:
    for p in iter_inputs(paths):
        try:
            text, _ = load(p)
        except (ScriptError, ValueError):
            continue
        try:
            cmds = parse(text)
        except ScriptError as e:
            yield p, [], [str(e)]
            continue
        yield p, cmds, labels_check(cmds)


def cmd_stats(args: argparse.Namespace) -> int:
    top: Counter = Counter()
    sub: Counter = Counter()
    unknown: Counter = Counter()
    files: Counter = Counter()
    nfiles = 0
    for p, cmds, _ in collect(args.paths):
        nfiles += 1
        seen = set()
        for c in cmds:
            if c.known:
                top[c.name] += 1
                seen.add(c.name)
            else:
                unknown[c.name] += 1
            if c.sub is not None:
                (sub if c.sub.known else unknown)[c.sub.name] += 1
                seen.add("ACTOR:" + c.sub.name)
        files.update(seen)
    print(f"# {nfiles} scripts")
    print(f"{'tag':14s} {'top':>6s} {'actor':>6s} {'files':>6s}  handler(main/actor)")
    for i, (name, mh, _, ah, _) in enumerate(TAGS):
        h = f"{mh:08X}" + (f"/{ah:08X}" if ah else "")
        nf = max(files[name], files["ACTOR:" + name])
        print(f"{name:14s} {top[name]:6d} {sub[name]:6d} {nf:6d}  {h}")
    unused = [t[0] for t in TAGS if not top[t[0]] and not sub[t[0]]]
    print(f"# unused: {' '.join(unused)}")
    for name, n in unknown.most_common():
        print(f"# unknown {name!r}: {n}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    bad = 0
    for p, cmds, problems in collect(args.paths):
        notes = [f"line {c.line}: <{c.name}> {c.note}" for c in cmds
                 if c.note and c.note not in ("no-op here",)]
        notes += [f"line {c.sub.line}: <ACTOR>\"{c.actor}\"<{c.sub.name}> {c.sub.note}" for c in cmds
                  if c.sub is not None and c.sub.note]
        enders = [c for c in cmds if c.name in ("END", "ENDLESS")]
        if not enders:
            notes.append("no <END> or <ENDLESS>")
        elif cmds and cmds[-1].name not in ("END", "ENDLESS"):
            notes.append(f"last command is <{cmds[-1].name}>, not <END>")
        for msg in problems + notes:
            print(f"{p.name}: {msg}")
            bad += 1
    print(f"# {bad} findings")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("list", help="list the commands of one script")
    p.add_argument("file")
    p.add_argument("--csv", help="message file for a bare .txt")
    p.add_argument("--messages", action="store_true", help="show the message each SPEAK selects")
    p.add_argument("--skipped", action="store_true", help="show the text the interpreter skips")
    p = sp.add_parser("stats", help="count tags over many scripts")
    p.add_argument("paths", nargs="+")
    p = sp.add_parser("check", help="report malformed arguments, unknown tags, missing labels")
    p.add_argument("paths", nargs="+")
    args = ap.parse_args()
    return {"list": cmd_list, "stats": cmd_stats, "check": cmd_check}[args.cmd](args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
