"""Command table of jaiseq.py against the tables in main.dol.

usage: command_table.py main.dol

AudioSeq_CmdArgFormats (0x80391344): 64 words for commands C0..FF, argument
count in the high half, two bits per argument in the low half (0 u8, 1 u16,
2 u24, 3 register/port byte). AudioSeq_CmdHandlers (0x80391444): 64 function
pointers. Proves that jaiseq.COMMANDS has exactly the commands that have a
handler and the argument layout the game's table gives them.
"""
import struct
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "formats"))
import jaiseq as J

FORMATS, HANDLERS = 0x80391344, 0x80391444
fails = 0
def check(ok, text):
    global fails
    print(("PASS " if ok else "FAIL ") + text)
    fails += 0 if ok else 1

dol = Path(sys.argv[1]).read_bytes()
offs = struct.unpack(">18I", dol[0x00:0x48])
addrs = struct.unpack(">18I", dol[0x48:0x90])
sizes = struct.unpack(">18I", dol[0x90:0xD8])
def read(addr, n):
    for o, a, s in zip(offs, addrs, sizes):
        if s and a <= addr and addr + n <= a + s:
            return dol[o + addr - a:o + addr - a + n]
    raise SystemExit("address %08X not in the file" % addr)

fmt = struct.unpack(">64I", read(FORMATS, 0x100))
hnd = struct.unpack(">64I", read(HANDLERS, 0x100))
with_handler = {0xC0 + i for i in range(64) if hnd[i]}
check(with_handler == set(J.COMMANDS), "commands with a handler: %d, all in jaiseq.COMMANDS and no others" % len(with_handler))
check({0xC0 + i for i in range(64) if not hnd[i]} == set(J.NO_HANDLER),
      "slots without a handler: %s" % " ".join("%02X" % (0xC0 + i) for i in range(64) if not hnd[i]))
bad = []
for i in range(64):
    cmd = 0xC0 + i
    if cmd not in J.COMMANDS:
        continue
    n = fmt[i] >> 16
    layout = "".join("bhtr"[(fmt[i] >> (2 * k)) & 3] for k in range(n))
    if layout != J.COMMANDS[cmd][1]:
        bad.append("%02X game '%s' tool '%s'" % (cmd, layout, J.COMMANDS[cmd][1]))
check(not bad, "argument layouts equal the game's table %s" % bad)
text = [(a, s) for o, a, s in list(zip(offs, addrs, sizes))[:7] if s]
check(all(any(a <= h < a + s for a, s in text) for h in hnd if h), "every handler pointer lies in a text section")
sys.exit(1 if fails else 0)
