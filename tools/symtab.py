"""Read and edit decomp-toolkit symbols.txt files while preserving layout."""

import bisect
import re
from pathlib import Path
from typing import Dict, List, Optional

LINE_RE = re.compile(
    r"^(?P<name>\S+) = (?P<section>[^:]+):0x(?P<addr>[0-9A-Fa-f]+); // (?P<attrs>.*)$"
)

AUTO_PREFIXES = ("fn_", "lbl_", "jumptable_", "gap_", "@")


def is_auto(name: str) -> bool:
    return name.startswith(AUTO_PREFIXES)


class Symbol:
    def __init__(self, idx: int, name: str, section: str, addr: int, attrs: str):
        self.idx = idx
        self.name = name
        self.section = section
        self.addr = addr
        self.attrs = attrs

    @property
    def type(self) -> str:
        m = re.search(r"type:(\w+)", self.attrs)
        return m.group(1) if m else ""

    @property
    def size(self) -> int:
        m = re.search(r"size:0x([0-9A-Fa-f]+)", self.attrs)
        return int(m.group(1), 16) if m else 0

    def line(self) -> str:
        return f"{self.name} = {self.section}:0x{self.addr:08X}; // {self.attrs}"


class SymbolTable:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.lines: List[str] = self.path.read_text().splitlines()
        self.symbols: List[Symbol] = []
        for i, line in enumerate(self.lines):
            m = LINE_RE.match(line)
            if m:
                self.symbols.append(
                    Symbol(i, m.group("name"), m.group("section"), int(m.group("addr"), 16), m.group("attrs"))
                )
        self.renamed = 0

    def by_addr(self) -> Dict[int, List[Symbol]]:
        out: Dict[int, List[Symbol]] = {}
        for s in self.symbols:
            out.setdefault(s.addr, []).append(s)
        return out

    def names(self) -> set:
        return {s.name for s in self.symbols}

    def at(self, addr: int, types=("function", "object")) -> Optional[Symbol]:
        for s in self.symbols:
            if s.addr == addr and s.type in types:
                return s
        return None

    def section_of(self, addr: int) -> Optional[str]:
        best = None
        for s in self.symbols:
            if s.addr <= addr and (best is None or s.addr > best.addr):
                best = s
        return best.section if best else None

    def rename(self, addr: int, new_name: str, types=("function", "object"), scope_global: bool = True) -> bool:
        """Rename an auto-named symbol at `addr`. Returns True if changed."""
        sym = self.at(addr, types)
        if sym is None or not is_auto(sym.name) or new_name in self.names():
            return False
        sym.name = new_name
        if scope_global and "scope:local" in sym.attrs:
            sym.attrs = sym.attrs.replace("scope:local", "scope:global")
        self.lines[sym.idx] = sym.line()
        self.renamed += 1
        return True

    def save(self) -> None:
        self.path.write_text("\n".join(self.lines) + "\n")


ASM_REF_RE = re.compile(r'^(?P<sym>"[^"]+"|[^@\s()"]+)@(?P<rel>ha|l|h|sda21)(?:\((?P<reg>r\d+)\))?$')
_ASM_SUFFIX_RE = re.compile(r"^(?P<name>.+)_(?P<addr>[0-9A-Fa-f]{8})$")


def asm_symbol_addr(name: str, sym_addr: Dict[str, int]) -> Optional[int]:
    """Address of a symbol as dtk spells it in assembly.

    dtk quotes names that hold characters the assembler would reject
    (`"__vt__10TParamT<l>"`, `"@51_80394880"`) and appends `_<address>` to
    local names that occur more than once (`AreWeInitialized_804D9598`).
    `sym_addr` maps the names of symbols.txt to addresses."""
    name = name.strip('"')
    a = sym_addr.get(name)
    if a is not None:
        return a
    m = _ASM_SUFFIX_RE.match(name)
    if m and (m.group("name") in sym_addr or m.group("name").startswith(("lbl_", "fn_", "@", "jumptable_"))):
        return int(m.group("addr"), 16)
    if name.startswith(("lbl_", "fn_")):
        try:
            return int(name.rsplit("_", 1)[1], 16)
        except ValueError:
            return None
    return None


def switch_tables(table: "SymbolTable", dol) -> set:
    """Addresses of the switch tables: objects whose words all point inside one
    function, past its first instruction. Told by content, because dtk's
    placeholder name `jumptable_<address>` goes away when a table is named."""
    funcs = sorted((s.addr, s.addr + s.size) for s in table.symbols if s.type == "function" and s.size)
    starts = [a for a, _ in funcs]
    out = set()
    for s in table.symbols:
        if s.type != "object" or s.section not in (".data", ".rodata", ".sdata") or s.size < 8 or s.size % 4:
            continue
        words = [dol.u32(a) or 0 for a in range(s.addr, s.addr + s.size, 4)]
        i = bisect.bisect_right(starts, words[0]) - 1
        if i >= 0 and all(funcs[i][0] < w < funcs[i][1] for w in words):
            out.add(s.addr)
    return out
