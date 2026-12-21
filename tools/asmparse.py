"""Parse decomp-toolkit generated assembly into functions and instructions."""

import json
import re
from pathlib import Path
from typing import Dict, Iterator, List, Optional

INSN_RE = re.compile(
    r"^/\* (?P<addr>[0-9A-F]{8}) [0-9A-F]{8}  (?P<bytes>(?:[0-9A-F]{2} ){4})\*/\t(?P<mn>[a-z.+\-0-9_]+)\s*(?P<ops>.*)$"
)
FN_RE = re.compile(r"^\.fn (?P<name>\S+), (?P<scope>\w+)")
ENDFN_RE = re.compile(r"^\.endfn (?P<name>\S+)")
LABEL_RE = re.compile(r"^(?P<name>\.L_[0-9A-F]+|[A-Za-z_@$][^\s:]*):$")


class Insn:
    __slots__ = ("addr", "mn", "ops", "raw")

    def __init__(self, addr: int, mn: str, ops: str, raw: int):
        self.addr = addr
        self.mn = mn
        self.ops = [o.strip() for o in ops.split(",")] if ops else []
        self.raw = raw

    def __repr__(self) -> str:
        return f"{self.addr:08X} {self.mn} {', '.join(self.ops)}"


class Function:
    def __init__(self, name: str, scope: str, path: Path):
        self.name = name
        self.scope = scope
        self.path = path
        self.insns: List[Insn] = []

    @property
    def addr(self) -> int:
        return self.insns[0].addr if self.insns else 0

    @property
    def size(self) -> int:
        return 4 * len(self.insns)

    def calls(self) -> List[str]:
        return [i.ops[0] for i in self.insns if i.mn == "bl" and i.ops]


def current_asm_files(asm_dir: Path) -> List[Path]:
    """The .s files of the current split.

    dtk does not delete the assembly of units that no longer exist, so after
    splits.txt changes the folder also holds files from earlier splits. When
    dtk's config.json is next to the folder, only the units it lists are
    returned; otherwise every .s file."""
    asm_dir = Path(asm_dir)
    paths = sorted(asm_dir.rglob("*.s"))  # units may sit in subfolders
    cfg = asm_dir.parent / "config.json"
    if cfg.is_file():
        try:
            units = json.loads(cfg.read_text()).get("units", [])
        except ValueError:
            units = []
        keep = set()
        for u in units:
            name = Path(u.get("name", ""))
            keep.add(asm_dir / name.with_suffix(".s") if name.suffix in (".c", ".cpp", ".cp", ".s", ".S")
                     else asm_dir / (str(name) + ".s"))
        cur = [p for p in paths if p in keep]
        if cur:
            return cur
    return paths


def iter_functions(asm_dir: Path) -> Iterator[Function]:
    for path in current_asm_files(asm_dir):
        cur: Optional[Function] = None
        with path.open() as fh:
            for line in fh:
                line = line.rstrip("\n")
                if cur is None:
                    m = FN_RE.match(line)
                    if m:
                        cur = Function(m.group("name"), m.group("scope"), path)
                    continue
                if ENDFN_RE.match(line):
                    yield cur
                    cur = None
                    continue
                m = INSN_RE.match(line)
                if m:
                    raw = int(m.group("bytes").replace(" ", ""), 16)
                    cur.insns.append(Insn(int(m.group("addr"), 16), m.group("mn"), m.group("ops"), raw))


def load_functions(asm_dir: Path) -> Dict[int, Function]:
    return {f.addr: f for f in iter_functions(asm_dir) if f.insns}
