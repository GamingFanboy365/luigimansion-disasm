"""Cross-references for naming passes: who calls what, who touches which data.

Built from the dtk-generated assembly (build/GLME01/asm) and symbols.txt.
Data addresses are recovered with a small per-function register tracker:
`lis rX, sym@ha` + `addi/ori rY, rX, sym@l` (and one further `addi` of a
constant), loads and stores through `sym@l(rX)`, and small-data accesses
`sym@sda21(r0)`.

    from xrefs import XRefs
    x = XRefs.load()
    x.data_refs[func_addr]     -> set of data addresses
    x.readers[data_addr]       -> set of function addresses
    x.callers[func_addr]       -> set of function addresses
"""

import re
from collections import defaultdict
from pathlib import Path
from typing import Dict, Set

from asmparse import Function, iter_functions
from symtab import SymbolTable

ROOT = Path(__file__).resolve().parent.parent
ASM_DIR = ROOT / "build/GLME01/asm"
SYMBOLS = ROOT / "config/GLME01/symbols.txt"

SYM_RE = re.compile(r"^(?P<sym>[^@\s()]+)@(?P<rel>ha|l|h|sda21)(?:\((?P<reg>r\d+)\))?$")


class XRefs:
    def __init__(self, functions: Dict[int, Function], sym_addr: Dict[str, int]):
        self.functions = functions
        self.by_name = {f.name: a for a, f in functions.items()}
        self.sym_addr = sym_addr
        self.data_refs: Dict[int, Set[int]] = defaultdict(set)
        self.readers: Dict[int, Set[int]] = defaultdict(set)
        self.calls: Dict[int, Set[int]] = defaultdict(set)
        self.callers: Dict[int, Set[int]] = defaultdict(set)
        for addr, f in functions.items():
            self._scan(addr, f)

    @classmethod
    def load(cls, asm_dir: Path = ASM_DIR, symbols: Path = SYMBOLS) -> "XRefs":
        st = SymbolTable(symbols)
        sym_addr = {s.name: s.addr for s in st.symbols}
        funcs = {f.addr: f for f in iter_functions(asm_dir) if f.insns}
        return cls(funcs, sym_addr)

    def _resolve(self, op: str):
        m = SYM_RE.match(op)
        if not m:
            return None
        a = self.sym_addr.get(m.group("sym"))
        if a is None and m.group("sym").startswith(("lbl_", "fn_")):
            try:
                a = int(m.group("sym").rsplit("_", 1)[1], 16)
            except ValueError:
                a = None
        return (a, m.group("rel"), m.group("reg"))

    def _add_data(self, fa: int, da: int):
        self.data_refs[fa].add(da)
        self.readers[da].add(fa)

    def _scan(self, fa: int, f: Function):
        hi = {}  # reg -> address from lis sym@ha
        val = {}  # reg -> full address
        for ins in f.insns:
            ops = ins.ops
            if ins.mn in ("bl", "b") and ops:
                t = self.by_name.get(ops[0])
                if t is None and ops[0].startswith("fn_"):
                    try:
                        t = int(ops[0][3:], 16)
                    except ValueError:
                        t = None
                if t is not None and t in self.functions and t != fa:
                    self.calls[fa].add(t)
                    self.callers[t].add(fa)
                continue
            if not ops:
                continue
            dst = ops[0]
            if ins.mn == "lis" and len(ops) == 2:
                r = self._resolve(ops[1])
                val.pop(dst, None)
                if r and r[1] == "ha":
                    hi[dst] = r[0]
                else:
                    hi.pop(dst, None)
                continue
            if ins.mn in ("addi", "ori") and len(ops) == 3:
                r = self._resolve(ops[2])
                if r and r[1] == "l" and r[0] is not None:
                    self._add_data(fa, r[0])
                    val[dst] = r[0]
                    hi.pop(dst, None)
                    continue
                if ops[1] in val and re.match(r"^-?(0x[0-9a-fA-F]+|\d+)$", ops[2]):
                    a = val[ops[1]] + int(ops[2], 0)
                    self._add_data(fa, a)
                    val[dst] = a
                    hi.pop(dst, None)
                    continue
            # memory operand: sym@l(rX) / sym@sda21(r0)
            for op in ops[1:]:
                r = self._resolve(op)
                if r and r[0] is not None and r[1] in ("l", "sda21"):
                    self._add_data(fa, r[0])
            hi.pop(dst, None)
            val.pop(dst, None)
