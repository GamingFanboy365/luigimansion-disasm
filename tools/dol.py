"""Minimal GameCube DOL reader shared by the analysis tools."""

import struct
from pathlib import Path
from typing import List, Optional, Tuple


class Dol:
    def __init__(self, path: Path):
        self.data = Path(path).read_bytes()
        hdr = self.data[:0x100]
        offs = struct.unpack(">18I", hdr[0x00:0x48])
        addrs = struct.unpack(">18I", hdr[0x48:0x90])
        sizes = struct.unpack(">18I", hdr[0x90:0xD8])
        self.bss_addr, self.bss_size, self.entry = struct.unpack(">3I", hdr[0xD8:0xE4])
        # (address, file offset, size, is_text)
        self.sections: List[Tuple[int, int, int, bool]] = [
            (a, o, s, i < 7) for i, (o, a, s) in enumerate(zip(offs, addrs, sizes)) if s
        ]

    def _find(self, addr: int, n: int) -> Optional[int]:
        for a, o, s, _ in self.sections:
            if a <= addr and addr + n <= a + s:
                return o + addr - a
        return None

    def read(self, addr: int, n: int) -> Optional[bytes]:
        off = self._find(addr, n)
        return None if off is None else self.data[off:off + n]

    def u32(self, addr: int) -> Optional[int]:
        b = self.read(addr, 4)
        return None if b is None else struct.unpack(">I", b)[0]

    def u16(self, addr: int) -> Optional[int]:
        b = self.read(addr, 2)
        return None if b is None else struct.unpack(">H", b)[0]

    def is_text(self, addr: int) -> bool:
        return any(a <= addr < a + s for a, _, s, t in self.sections if t)

    def is_mapped(self, addr: int) -> bool:
        return any(a <= addr < a + s for a, _, s, _ in self.sections) or (
            self.bss_addr <= addr < self.bss_addr + self.bss_size
        )

    def cstring(self, addr: int, limit: int = 512) -> Optional[str]:
        off = self._find(addr, 1)
        if off is None:
            return None
        end = self.data.find(b"\0", off, off + limit)
        if end < 0:
            return None
        try:
            return self.data[off:end].decode("ascii")
        except UnicodeDecodeError:
            return None

    def data_ranges(self):
        """Yield (address, size) of initialised non-text sections."""
        for a, _, s, t in self.sections:
            if not t:
                yield a, s

    def text_ranges(self):
        for a, _, s, t in self.sections:
            if t:
                yield a, s
