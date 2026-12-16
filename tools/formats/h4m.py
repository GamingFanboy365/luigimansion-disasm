#!/usr/bin/env python3
"""HVQM4 (.h4m) movie container: parser, audio decoder and packet dumper.

Luigi's Mansion ships one movie, files/Movie/pikminS.h4m (the Pikmin
trailer, opened from main.dol as "/movie/pikminS.h4m").

Container (all integers big-endian)
-----------------------------------
File header, 0x44 bytes:
  0x00  char[16]  "HVQM4 1.3" padded with NULs
  0x10  u32       header size (0x44)
  0x14  u32       body size (file size - 0x44)
  0x18  u32       block count
  0x1C  u32       video frame count
  0x20  u32       audio packet count
  0x24  u32       microseconds per video frame (33367 = 29.97 fps)
  0x28  u32       largest video packet
  0x2C  u32       reserved (0)
  0x30  u32       audio buffer size (total audio bytes in this file)
  0x34  u16, u16  width, height
  0x38  u8, u8    chroma subsampling h, v (2, 2 = 4:2:0)
  0x3A  u8        video mode (0)
  0x3B  u8        reserved
  0x3C  u8        audio format (4 in Luigi's Mansion: AFC ADPCM, see below)
  0x3D  u8        audio bits (0 for AFC)
  0x3E  u8        audio flags
  0x3F  u8        audio tracks - 1
  0x40  u32       audio sample rate (32000)

Each block (a GOP of usually 30 frames) starts with a 0x14 byte header:
  0x00  u32  size of the previous block's payload
  0x04  u32  size of this block's payload (after this header)
  0x08  u32  video packets in block
  0x0C  u32  audio packets in block
  0x10  u32  0x01000000

then packets, each with an 8 byte header:
  0x00  u16  kind: 0 = audio, 1 = video
  0x02  u16  audio: 0xFF00 in this file; video: 0x10 I, 0x20 P, 0x30 B frame
  0x04  u32  payload size
Video payloads start with a u32 display index relative to the block.

Audio (format 4): Nintendo AFC ADPCM
------------------------------------
The audio packets concatenate into one stream (block 0 carries a 128 KiB
pre-roll, later blocks one second each). The stream is a sequence of 9-byte
frames alternating left / right channel. Each frame is a header byte
(high nibble = shift, low nibble = coefficient pair index) and 8 bytes of
4-bit codes, high nibble first, giving 16 samples:

    sample = (NIBBLE[code] << shift) + ((c1 * hist1 + c2 * hist2) >> 11)

truncated to 16 bits (no clamping). This was taken from the game's own
CPU-side decoder at 0x8019426C in main.dol, and both tables below were read
from main.dol .data at 0x8038F080 (coefficients) and 0x8038F0C0 (nibbles).

Video: HVQM4 1.3, decoded by hvqm4.py (a reimplementation of the game's own
decoder, verified byte-for-byte against it; see docs/formats.md). Frames
come out as planar YCbCr 4:2:0.

Usage:
  h4m.py info   FILE
  h4m.py audio  FILE OUT.wav
  h4m.py video  FILE OUT.y4m [--start N] [--count N]   (YUV4MPEG2, plays in mpv/ffmpeg)
  h4m.py frames FILE OUTDIR  [--start N] [--count N]   (one PNG per frame)
  h4m.py dump   FILE OUTDIR                            (raw packets, for analysis)

To get an ordinary video file with sound:
  h4m.py video pikminS.h4m pikmin.y4m && h4m.py audio pikminS.h4m pikmin.wav
  ffmpeg -i pikmin.y4m -i pikmin.wav -c:v libx264 -c:a aac pikmin.mp4
"""

import argparse
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from afc import afc_decode, write_wav  # noqa: E402
from hvqm4 import decode_frames, yuv_to_rgba  # noqa: E402
from gxtexture import write_png  # noqa: E402

FRAME_TYPES = {0x10: "I", 0x20: "P", 0x30: "B"}


@dataclass
class Header:
    version: str
    header_size: int
    body_size: int
    blocks: int
    video_frames: int
    audio_packets: int
    usec_per_frame: int
    max_video_packet: int
    reserved: int
    audio_buffer_size: int
    width: int
    height: int
    chroma_h: int
    chroma_v: int
    video_mode: int
    reserved2: int
    audio_format: int
    audio_bits: int
    audio_flags: int
    audio_tracks: int
    sample_rate: int

    SIZE = 0x44

    @classmethod
    def parse(cls, data: bytes) -> "Header":
        if data[:5] != b"HVQM4":
            raise ValueError("not an HVQM4 file")
        version = data[5:16].rstrip(b"\0").decode("ascii").strip()
        f = struct.unpack(">9I2H8BI", data[0x10:0x44])
        h = cls(version, *f[:18], f[18] + 1, f[19])
        if h.header_size != cls.SIZE:
            raise ValueError(f"unexpected header size {h.header_size:#x}")
        return h


@dataclass
class Packet:
    kind: int
    type: int
    offset: int
    data: bytes

    @property
    def is_audio(self) -> bool:
        return self.kind == 0


@dataclass
class Block:
    index: int
    offset: int
    prev_size: int
    size: int
    video_count: int
    audio_count: int
    packets: List[Packet] = field(default_factory=list)


class H4M:
    def __init__(self, data: bytes):
        self.data = data
        self.header = Header.parse(data)
        self.blocks: List[Block] = []
        pos = Header.SIZE
        end = Header.SIZE + self.header.body_size
        while pos + 0x14 <= end and len(self.blocks) < self.header.blocks:
            prev, size, nv, na, marker = struct.unpack(">5I", data[pos:pos + 0x14])
            if marker != 0x01000000:
                raise ValueError(f"bad block marker at {pos:#x}")
            blk = Block(len(self.blocks), pos, prev, size, nv, na)
            p = pos + 0x14
            bend = p + size
            while p < bend:
                kind, typ, sz = struct.unpack(">HHI", data[p:p + 8])
                blk.packets.append(Packet(kind, typ, p, data[p + 8:p + 8 + sz]))
                p += 8 + sz
            if p != bend:
                raise ValueError(f"block {blk.index} overruns its size")
            self.blocks.append(blk)
            pos = bend
        self.trailer = data[pos:end]

    def audio_stream(self) -> bytes:
        return b"".join(p.data for b in self.blocks for p in b.packets if p.is_audio)

    def video_packets(self):
        for b in self.blocks:
            for p in b.packets:
                if not p.is_audio:
                    yield b, p


def cmd_info(m: H4M) -> None:
    h = m.header
    print(f"HVQM4 {h.version}  {h.width}x{h.height}  chroma {h.chroma_h}x{h.chroma_v}  mode {h.video_mode}")
    print(f"  {h.video_frames} frames @ {1e6 / h.usec_per_frame:.3f} fps "
          f"({h.video_frames * h.usec_per_frame / 1e6:.2f} s), {h.blocks} blocks")
    print(f"  audio: format {h.audio_format}, bits {h.audio_bits}, flags {h.audio_flags}, "
          f"{h.audio_tracks} track(s), {h.sample_rate} Hz, {h.audio_packets} packets, "
          f"{h.audio_buffer_size} bytes")
    print(f"  largest video packet {h.max_video_packet} bytes, trailer {len(m.trailer)} bytes")
    counts = {"I": 0, "P": 0, "B": 0}
    for _, p in m.video_packets():
        counts[FRAME_TYPES.get(p.type, "?")] = counts.get(FRAME_TYPES.get(p.type, "?"), 0) + 1
    print(f"  frame types: {counts}")
    for b in m.blocks[:3]:
        kinds = "".join("a" if p.is_audio else FRAME_TYPES.get(p.type, "?") for p in b.packets)
        print(f"  block {b.index} @ {b.offset:#x}: {b.size} bytes, {kinds}")


def cmd_video(m: H4M, args) -> None:
    h = m.header
    w, ht = h.width, h.height
    end = None if args.count is None else args.start + args.count
    packets = ((b.index, p.type, p.data) for b, p in m.video_packets())
    if args.cmd == "frames":
        args.out.mkdir(parents=True, exist_ok=True)
        f = None
    else:
        f = open(args.out, "wb")
        num, den = 1000000, h.usec_per_frame
        f.write(f"YUV4MPEG2 W{w} H{ht} F{num}:{den} Ip A1:1 C420jpeg XCOLORRANGE=FULL\n".encode())
    n = written = 0
    try:
        for blk, idx, yuv in decode_frames(packets, w, ht, h.chroma_h, h.chroma_v):
            if n >= args.start and (end is None or n < end):
                if f is None:
                    write_png(args.out / f"frame{n:05d}.png", yuv_to_rgba(yuv, w, ht), w, ht)
                else:
                    f.write(b"FRAME\n" + yuv)
                written += 1
            n += 1
            if end is not None and n >= end:
                break
            if n % 100 == 0:
                print(f"  {n}/{h.video_frames} frames", file=sys.stderr)
    finally:
        if f is not None:
            f.close()
    print(f"wrote {written} frames to {args.out}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("info", "audio", "dump", "video", "frames"):
        sp = sub.add_parser(name)
        sp.add_argument("file", type=Path)
        if name != "info":
            sp.add_argument("out", type=Path)
        if name in ("video", "frames"):
            sp.add_argument("--start", type=int, default=0, help="first frame to write")
            sp.add_argument("--count", type=int, default=None, help="number of frames to write")
    args = ap.parse_args()
    m = H4M(args.file.read_bytes())
    if args.cmd == "info":
        cmd_info(m)
    elif args.cmd == "audio":
        if m.header.audio_format != 4:
            sys.exit(f"audio format {m.header.audio_format} is not supported (only 4 = AFC)")
        chans = afc_decode(m.audio_stream(), 2)
        write_wav(args.out, chans, m.header.sample_rate)
        print(f"wrote {args.out}: {len(chans[0])} samples/channel, "
              f"{len(chans[0]) / m.header.sample_rate:.2f} s")
    elif args.cmd in ("video", "frames"):
        cmd_video(m, args)
    elif args.cmd == "dump":
        args.out.mkdir(parents=True, exist_ok=True)
        for b, p in m.video_packets():
            idx = struct.unpack(">I", p.data[:4])[0]
            name = f"b{b.index:03d}_f{idx:02d}_{FRAME_TYPES.get(p.type, 'X')}.hvq"
            (args.out / name).write_bytes(p.data)
        (args.out / "audio.afc").write_bytes(m.audio_stream())
        print(f"dumped packets to {args.out}")
    return 0


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
