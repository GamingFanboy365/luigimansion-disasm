#!/usr/bin/env python3
"""Nintendo AFC ADPCM: decoder for .afc stream files and H4M movie audio.

Frame: 9 bytes = header byte (high nibble shift, low nibble coefficient
pair index) + 8 bytes of 4-bit codes, high nibble first (16 samples).
Stereo streams alternate frames: left, right, left, ...

    sample = (NIBBLE[code] << shift) + ((c1 * hist1 + c2 * hist2) >> 11)

truncated to 16 bits. Arithmetic and both tables come from main.dol: the
CPU-side decoder at 0x8019426C and .data 0x8038F080 / 0x8038F0C0.

.afc file header (0x20 bytes, big-endian):
  0x00 u32 data size        0x04 u32 samples per channel
  0x08 u16 sample rate      0x0A u16 format? (4, same value as H4M AFC audio)
  0x0C u16 samples/frame (16)  0x0E u16 unknown (0x1E)
  0x10 u32 loop flag        0x14 u32 loop start sample
  0x18..0x1F zero

Usage: afc.py FILE.afc OUT.wav
"""

import struct
import sys
import wave
from pathlib import Path
from typing import List

AFC_COEFS = [
    (0, 0), (2048, 0), (0, 2048), (1024, 1024),
    (4096, -2048), (3584, -1536), (3072, -1024), (4608, -2560),
    (4200, -2248), (4800, -2300), (5120, -3072), (2048, -2048),
    (1024, -1024), (-1024, 1024), (-1024, 0), (-2048, 0),
]
AFC_NIBBLES = [0, 1, 2, 3, 4, 5, 6, 7, -8, -7, -6, -5, -4, -3, -2, -1]

def afc_decode(stream: bytes, channels: int = 2) -> List[List[int]]:
    """Decode interleaved 9-byte AFC frames into per-channel sample lists."""
    hist = [[0, 0] for _ in range(channels)]
    out: List[List[int]] = [[] for _ in range(channels)]
    nframes = len(stream) // 9
    for i in range(nframes):
        ch = i % channels
        frame = stream[i * 9:i * 9 + 9]
        shift = frame[0] >> 4
        c1, c2 = AFC_COEFS[frame[0] & 0xF]
        h1, h2 = hist[ch]
        samples = out[ch]
        for byte in frame[1:]:
            for code in (byte >> 4, byte & 0xF):
                s = (AFC_NIBBLES[code] << shift) + ((c1 * h1 + c2 * h2) >> 11)
                s = ((s + 0x8000) & 0xFFFF) - 0x8000  # extsh: wrap to 16 bits
                samples.append(s)
                h2, h1 = h1, s
        hist[ch] = [h1, h2]
    return out


def write_wav(path: Path, channels: List[List[int]], rate: int) -> None:
    n = min(len(c) for c in channels)
    frames = bytearray()
    for i in range(n):
        for c in channels:
            frames += struct.pack("<h", c[i])
    with wave.open(str(path), "wb") as w:
        w.setnchannels(len(channels))
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(bytes(frames))



def parse_header(data: bytes) -> dict:
    size, samples, rate, fmt, spf, unk, loop, loop_start = struct.unpack(">IIHHHHII", data[:0x18])
    return {"data_size": size, "samples": samples, "rate": rate, "format": fmt,
            "samples_per_frame": spf, "unknown": unk, "loop": loop, "loop_start": loop_start}


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    data = Path(sys.argv[1]).read_bytes()
    h = parse_header(data)
    chans = afc_decode(data[0x20:0x20 + h["data_size"]], 2)
    for c in chans:
        del c[h["samples"]:]
    write_wav(Path(sys.argv[2]), chans, h["rate"])
    print(f"{sys.argv[1]}: {h}")
    print(f"wrote {sys.argv[2]}: {len(chans[0])} samples/channel, {len(chans[0]) / h['rate']:.2f} s")
    return 0


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
