#!/usr/bin/env python3
"""HVQM4 1.3 video decoder (the codec inside Luigi's Mansion's .h4m movies).

Clean-room reimplementation written from the decoder in the game's own
main.dol (GLME01, 0x801FA5EC-0x80200094). Every stage below names the routine
it was transcribed from; docs/formats.md describes the bitstream. The output
was checked against the game's code itself, run under emulation
(tools/hvqm4_emu.py): frames come out byte-identical.

Output is planar YCbCr 4:2:0 (Y plane, then Cb, then Cr), the same buffer
layout the game hands to its YUV->texture converter.
"""

import struct
from typing import Optional

# --- tables built by fn_801FA5EC ------------------------------------------

# lbl_804CD308[0..15]: 1/range scale used for basis vectors, indexed by
# (max - min) of the 4x4 nest window.
RANGE_SCALE = [0] + [(0x1000 // (16 * i)) << 4 for i in range(1, 16)]


def clip8(v: int) -> int:
    return 0 if v < 0 else 255 if v > 255 else v


# --- bit reader and Huffman trees (fn_801FB198, fn_801FB1D8, fn_801FAA68) ---


class BitReader:
    """MSB-first reader over big-endian 32-bit words."""

    __slots__ = ("data", "pos", "size")

    def __init__(self, data: bytes):
        self.data = data
        self.size = len(data)
        self.pos = 0

    def bit(self) -> int:
        p = self.pos
        self.pos = p + 1
        if (p >> 3) >= self.size:
            return 0
        return (self.data[p >> 3] >> (7 - (p & 7))) & 1

    def bits8(self) -> int:  # fn_801FAD34
        v = 0
        for _ in range(8):
            v = (v << 1) | self.bit()
        return v


class Tree:
    """A decode table: 0x200 node slots per branch, leaves at index < 0x100."""

    __slots__ = ("next", "root", "arr0", "arr1")

    def __init__(self):
        self.next = 0x100
        self.root = 0
        self.arr0 = [0] * 0x200
        self.arr1 = [0] * 0x200

    def build(self, br: Optional[BitReader], signed: bool, shift: int):
        """fn_801FF5B8's tree set-up plus the recursive builder fn_801FAA68."""
        self.next = 0x100
        if br is None:
            self.root = 0
            return

        def node() -> int:
            if br.bit():
                n = self.next
                self.next += 1
                self.arr0[n] = node()
                self.arr1[n] = node()
                return n
            sym = br.bits8()
            v = sym - 256 if signed and sym > 0x7F else sym
            v = (v << shift) & 0xFFFF
            self.arr0[sym] = v - 0x10000 if v & 0x8000 else v
            return sym

        self.root = node()

    def decode(self, br: BitReader) -> int:
        n = self.root
        a0, a1 = self.arr0, self.arr1
        while n >= 0x100:
            n = a1[n] if br.bit() else a0[n]
        return a0[n]


# --- plane state (fn_801FA94C, fn_801FF154) --------------------------------


class Plane:
    """One plane's block map: a (dc, type) byte pair per 4x4 block.

    All three maps live back to back in one buffer (ctx+0x6CD8 in the game),
    each with a one-block border that fn_801FF154 fills with dc 0x7F,
    type 0xFF. The nest builder can read past the luma map into the chroma
    maps, so the shared buffer is modelled exactly.
    """

    def __init__(self, mem: bytearray, base: int, width: int, height: int, hs: int, vs: int):
        self.hs, self.vs = hs, vs
        self.pw = width >> hs  # pixel size
        self.ph = height >> vs
        self.w = width // (4 << hs)  # size in 4x4 blocks
        self.h = height // (4 << vs)
        self.stride = self.w + 2
        # Blocks of one 8x8 luma macroblock in this plane, as (block-map
        # offset in blocks, pixel offset); plane+0x10 / plane+0x18 in the game.
        mb = [(0, 0), (self.stride, 4 * self.pw), (self.stride + 1, 4 * self.pw + 4), (1, 4)]
        self.mb_blocks = mb[:(2 >> hs) * (2 >> vs)]
        self.mem = mem
        self.base = base  # byte offset of block (-1, -1)
        self.size = 2 * self.stride * (self.h + 2)
        H, S = self.h + 2, self.stride
        for y in range(H):
            for x in range(S):
                if y in (0, H - 1) or x in (0, S - 1):
                    mem[base + 2 * (y * S + x)] = 0x7F
                    mem[base + 2 * (y * S + x) + 1] = 0xFF

    def at(self, x: int, y: int) -> int:
        """Byte offset of block (x, y), border included (interior is 1..w)."""
        return self.base + 2 * (y * self.stride + x)


class Decoder:
    """One decoder context (what the game keeps at lbl_804D949C)."""

    def __init__(self, width: int, height: int, hsamp: int = 2, vsamp: int = 2):
        self.width, self.height = width, height
        hs, vs = (1 if hsamp == 2 else 0), (1 if vsamp == 2 else 0)
        w4, h4 = width // 4, height // 4
        cw, ch = (w4 >> hs), (h4 >> vs)
        self.mem = bytearray(2 * ((w4 + 2) * (h4 + 2) + 2 * (cw + 2) * (ch + 2)) + 0x10000)
        self.planes = []
        base = 0
        for p in range(3):
            pl = Plane(self.mem, base, width, height, hs if p else 0, vs if p else 0)
            self.planes.append(pl)
            base += pl.size
        # ctx+0x6260 is set when width >= height (fn_801FF154)
        self.landscape = width >= height
        self.nest_w, self.nest_h = (0x46, 0x26) if self.landscape else (0x26, 0x46)
        self.nest = bytearray(self.nest_w * self.nest_h)
        self.t_type = Tree()   # ctx+0x30C0
        self.t_run = Tree()    # ctx+0x10B0
        self.t_dc = Tree()     # ctx+0x00A8
        self.t_basis = Tree()  # ctx+0x20B8
        self.t_mv = Tree()     # ctx+0x40C8
        self.t_mb = Tree()     # ctx+0x50D0
        self.frame_size = sum(p.pw * p.ph for p in self.planes)

    # -- I frames: fn_801FF5B8 ---------------------------------------------

    def decode_intra(self, payload: bytes, out: Optional[bytearray] = None, base: int = 0) -> bytearray:
        """Decode one I frame into out[base:] (payload starts after the
        4-byte display index)."""
        dc_shift, self.basis_shift = payload[0], payload[1]
        nest_x, nest_y = struct.unpack_from(">HH", payload, 4)
        hdr = 0x48  # streams are addressed from the end of the header

        def stream(i: int) -> Optional[BitReader]:
            off = struct.unpack_from(">I", payload, 8 + 4 * i)[0] + hdr
            size = struct.unpack_from(">I", payload, off)[0]
            return BitReader(payload[off + 4:off + 4 + size]) if size else None

        def raw(i: int) -> list:
            off = struct.unpack_from(">I", payload, 8 + 4 * i)[0] + hdr
            return [payload, off + 4]

        s = [None] * 16
        for i in (0, 1, 2, 3, 4, 5, 7, 8, 10, 11, 13, 14, 15):
            s[i] = stream(i)
        self.raw = [raw(6), raw(9), raw(12)]
        empty = BitReader(b"")
        s = [x if x is not None else empty for x in s]
        # Streams by header slot (offsets 0x08..0x44 in the frame header).
        type_l, run_l, type_c, run_c = s[0], s[1], s[2], s[3]
        dc = [s[4], s[7], s[10]]
        basis = [s[5], s[8], s[11]]
        dc_run = [s[13], s[14], s[15]]

        self.t_type.build(type_l if type_l.size else None, False, 0)
        self.t_run.build(run_l if run_l.size else None, False, 0)
        self.t_dc.build(dc[0] if dc[0].size else None, True, dc_shift)
        self.t_basis.build(basis[0] if basis[0].size else None, False, 2)
        self.dc_max = 0x7F << dc_shift
        self.dc_min = -0x80 << dc_shift
        self.basis_rd = basis

        self._read_types(type_l, run_l, type_c, run_c)
        self._read_dc(dc, dc_run)
        self._build_nest(nest_x, nest_y)
        if out is None:
            out = bytearray(self.frame_size)
        o = base
        for p in range(3):
            self._render_plane(p, out, o)
            o += self.planes[p].pw * self.planes[p].ph
        return out

    def _read_types(self, type_l, run_l, type_c, run_c):  # fn_801FAD98
        m = self.mem
        P = self.planes[0]
        run = 0
        for y in range(1, P.h + 1):
            o = P.at(1, y) + 1
            for x in range(P.w):
                if run == 0:
                    v = self.t_type.decode(type_l)
                    if v == 0:
                        run = self.t_run.decode(run_l)
                    m[o] = v & 0xFF
                else:
                    m[o] = 0
                    run -= 1
                o += 2
        C1, C2 = self.planes[1], self.planes[2]
        run = 0
        for y in range(1, C1.h + 1):
            o1, o2 = C1.at(1, y) + 1, C2.at(1, y) + 1
            for x in range(C1.w):
                if run == 0:
                    v = self.t_type.decode(type_c)
                    if v == 0:
                        run = self.t_run.decode(run_c)
                    m[o1] = v & 0xF
                    m[o2] = (v >> 4) & 0xF
                else:
                    m[o1] = m[o2] = 0
                    run -= 1
                o1 += 2
                o2 += 2

    def _read_dc(self, dc, dc_run):  # fn_801FB05C
        m = self.mem
        mn, mx = self.dc_min, self.dc_max
        for p, P in enumerate(self.planes):
            br, rbr = dc[p], dc_run[p]
            run = 0
            up = 2 * P.stride
            for y in range(1, P.h + 1):
                o = P.at(1, y)
                pred = m[o - up]
                for x in range(P.w):
                    if run == 0:
                        tot = 0
                        while True:
                            v = self.t_dc.decode(br)
                            tot += v
                            if not (v <= mn or v >= mx):
                                break
                        if tot == 0:
                            run = self.t_run.decode(rbr)
                    else:
                        tot = 0
                        run -= 1
                    cur = (pred + tot) & 0xFF
                    m[o] = cur
                    pred = (cur + 1 + m[o - up + 2]) >> 1
                    o += 2

    def _build_nest(self, nx, ny):  # fn_801FB248
        P = self.planes[0]
        m = self.mem
        nw, nh = self.nest_w, self.nest_h
        if P.w < nw:
            cw, mw = P.w, min(nw - P.w, P.w)
            zw = nw - P.w - mw
        else:
            cw, mw, zw = nw, 0, 0
        if P.h < nh:
            ch, mh = P.h, min(nh - P.h, P.h)
            zh = nh - P.h - mh
        else:
            ch, mh, zh = nh, 0, 0
        n = self.nest
        o = 0
        # Rows are read with the bordered stride from the interior origin and
        # may run past the luma map into the chroma maps, as in the game.
        src = P.at(1, 1) + 2 * (nx + ny * P.stride)
        for _ in range(ch):
            for i in range(cw):
                n[o] = m[src + 2 * i] >> 4
                o += 1
            for i in range(mw):
                n[o] = m[src + 2 * (cw - 1 - i)] >> 4
                o += 1
            for _ in range(zw):
                n[o] = 0
                o += 1
            src += 2 * P.stride
        r = o - nw
        for _ in range(mh):
            n[o:o + nw] = n[r:r + nw]
            o += nw
            r -= nw
        for _ in range(zh):
            n[o:o + nw] = bytes(nw)
            o += nw

    def _render_plane(self, p, out, base):  # fn_801FC230 / fn_801FC15C / fn_801FC018
        P = self.planes[p]
        m = self.mem
        stride = P.pw
        for by in range(1, P.h + 1):
            ay = by - 1 if by > 1 else by
            byy = by + 1 if by < P.h else by
            ca, cb, cc = P.at(1, ay), P.at(1, byy), P.at(1, by)
            left = m[cc]
            o = base + (by - 1) * 4 * stride
            for bx in range(P.w):
                j = 2 * bx
                c, t = m[cc + j], m[cc + j + 1]
                nj = j + 2 if bx < P.w - 1 else j
                if t == 0:
                    top = c if m[ca + j + 1] & 0x77 else m[ca + j]
                    bot = c if m[cb + j + 1] & 0x77 else m[cb + j]
                    right = c if m[cc + nj + 1] & 0x77 else m[cc + nj]
                    smooth_block(out, o, stride, c, top, bot, left, right)
                    left = c
                elif t == 8:
                    for r in range(4):
                        out[o + r * stride:o + r * stride + 4] = bytes((c, c, c, c))
                    left = c
                else:
                    self._texture_block(out, o, stride, c, t, p)
                    left = m[cc + nj]
                o += 4

    # -- P and B frames: fn_801FFAEC ---------------------------------------

    def decode_inter(self, payload: bytes, pool: bytearray, out: int, ref1: int, ref2: int):
        """Decode a P or B frame into pool[out:], predicting from the frames at
        pool[ref1:] and pool[ref2:]. The game passes (previous, current) for
        P frames and (older, newer) for B frames. Offsets index one shared
        buffer so that out-of-frame motion reads behave as in the game."""
        h = payload
        self.basis_shift, dc_shift = h[1], h[0]
        self.mv_bits = ((h[2], h[4]), (h[3], h[5]))  # [x/y][ref], ctx+0x6CD2..5
        self.dc_shift = dc_shift
        base = 0x4C

        def stream(i: int) -> BitReader:
            off = struct.unpack_from(">I", h, 8 + 4 * i)[0] + base
            size = struct.unpack_from(">I", h, off)[0]
            return BitReader(h[off + 4:off + 4 + size]) if size else BitReader(b"")

        def raw(i: int) -> list:
            off = struct.unpack_from(">I", h, 8 + 4 * i)[0] + base
            return [h, off + 4]

        type_l, run_l, type_c, run_c = stream(0), stream(1), stream(2), stream(3)
        dc = [stream(4), stream(7), stream(10)]
        basis = [stream(5), stream(8), stream(11)]
        self.raw = [raw(6), raw(9), raw(12)]
        mv_x, mv_y, mb_mode, mb_flag = stream(13), stream(14), stream(15), stream(16)

        def build(tree, br, signed, shift):
            tree.build(br if br.size else None, signed, shift)

        build(self.t_type, type_l, False, 0)
        build(self.t_run, run_l, False, 0)
        build(self.t_dc, dc[0], True, dc_shift)
        build(self.t_basis, basis[0], False, 2)
        build(self.t_mv, mv_x, True, 0)
        build(self.t_mb, mb_mode, False, 0)
        self.dc_max = 0x7F << dc_shift
        self.dc_min = -0x80 << dc_shift
        self.basis_rd = basis
        self.dc_rd = dc
        self.type_rd = (type_l, run_l, type_c, run_c)

        self._mb_pass(mb_flag, mb_mode)
        self._mb_render(pool, out, ref1, ref2, mv_x, mv_y)

    def _dc_escape(self, br) -> int:
        """Sum DC codes until one is inside the escape limits."""
        tot = 0
        mn, mx = self.dc_min, self.dc_max
        while True:
            v = self.t_dc.decode(br)
            tot += v
            if not (v <= mn or v >= mx):
                return tot

    def _run_escape(self, br) -> int:
        tot = 0
        while True:
            v = self.t_mb.decode(br)
            tot += v
            if v < 0xFF:
                return tot

    def _mb_pass(self, flag_rd, mode_rd):  # fn_801FE830
        """Read every macroblock's mode and every block's type (and the DC of
        intra macroblocks) into the block maps."""
        m = self.mem
        P = self.planes
        flag = run_flag = 0
        mode = run_mode = 0
        if flag_rd.size:
            flag = flag_rd.bit()
            run_flag = self._run_escape(flag_rd)
        if mode_rd.size:
            mode = mode_rd.bit() << 1
            mode |= mode_rd.bit()
            run_mode = self._run_escape(mode_rd)
        dc_pred = [0x7F, 0x7F, 0x7F]
        self.type_run = [0, 0]
        mbw, mbh = self.width // 8, self.height // 8
        for my in range(mbh):
            for mx in range(mbw):
                if run_mode == 0:
                    mode = MB_MODE_NEXT[mode_rd.bit()][mode]
                    run_mode = self._run_escape(mode_rd)
                run_mode -= 1
                origin = [pl.at(1 + mx * (2 >> pl.hs), 1 + my * (2 >> pl.vs)) for pl in P]
                if mode == 0:
                    for p, pl in enumerate(P):
                        for boff, _ in pl.mb_blocks:
                            dc_pred[p] += self._dc_escape(self.dc_rd[p])
                            m[origin[p] + 2 * boff] = dc_pred[p] & 0xFF
                    self._mb_types(origin, 0, 0)
                else:
                    dc_pred = [0x7F, 0x7F, 0x7F]
                    if run_flag == 0:
                        flag ^= 1
                        run_flag = self._run_escape(flag_rd)
                    run_flag -= 1
                    self._mb_types(origin, flag, mode)

    def _mb_types(self, origin, flag, mode):  # fn_801FD428
        m = self.mem
        P = self.planes
        tag = (mode << 5) | (flag << 4)
        if flag == 1:
            for p, pl in enumerate(P):
                for boff, _ in pl.mb_blocks:
                    m[origin[p] + 2 * boff + 1] = tag & 0xFF
            return
        type_l, run_l, type_c, run_c = self.type_rd
        for boff, _ in P[0].mb_blocks:
            o = origin[0] + 2 * boff + 1
            if self.type_run[0] == 0:
                v = self.t_type.decode(type_l)
                if v == 0:
                    m[o] = tag & 0xFF
                    self.type_run[0] = self.t_run.decode(run_l)
                else:
                    m[o] = (tag | v) & 0xFF
            else:
                m[o] = tag & 0xFF
                self.type_run[0] -= 1
        for boff, _ in P[1].mb_blocks:
            o1 = origin[1] + 2 * boff + 1
            o2 = origin[2] + 2 * boff + 1
            if self.type_run[1] == 0:
                v = self.t_type.decode(type_c)
                if v == 0:
                    m[o1] = m[o2] = tag & 0xFF
                    self.type_run[1] = self.t_run.decode(run_c)
                else:
                    m[o1] = (tag | (v & 0xF)) & 0xFF
                    m[o2] = (tag | ((v >> 4) & 0xF)) & 0xFF
            else:
                m[o1] = m[o2] = tag & 0xFF
                self.type_run[1] -= 1

    def _mv_component(self, br, bits) -> int:
        v = self.t_mv.decode(br) << bits
        for i in range(bits - 1, -1, -1):
            v += br.bit() << i
        return v

    def _mb_render(self, pool, out, ref1, ref2, mv_x, mv_y):  # fn_801FEC60
        m = self.mem
        P = self.planes
        plane_off = [0, P[0].pw * P[0].ph, P[0].pw * P[0].ph + P[1].pw * P[1].ph]
        last_ref = -1
        mvx = mvy = 0
        ref = ref1
        for my in range(self.height // 8):
            for mx in range(self.width // 8):
                origin = [pl.at(1 + mx * (2 >> pl.hs), 1 + my * (2 >> pl.vs)) for pl in P]
                dst = [out + plane_off[p] + (my * (8 >> pl.vs)) * pl.pw + mx * (8 >> pl.hs)
                       for p, pl in enumerate(P)]
                t = m[origin[0] + 1]
                mode = (t >> 5) & 3
                if mode == 0:
                    self._intra_mb(pool, origin, dst)
                    continue
                r = mode - 1
                if r != last_ref:
                    last_ref = r
                    ref = ref1 if r == 0 else ref2
                    mvx = mvy = 0
                bx, by = self.mv_bits[0][r], self.mv_bits[1][r]
                mvx += self._mv_component(mv_x, bx)
                lim = 1 << (bx + 5)
                if mvx >= lim:
                    mvx -= 2 * lim
                elif mvx < -lim:
                    mvx += 2 * lim
                mvy += self._mv_component(mv_y, by)
                lim = 1 << (by + 5)
                if mvy >= lim:
                    mvy -= 2 * lim
                elif mvy < -lim:
                    mvy += 2 * lim
                tx, ty = mx * 16 + mvx, my * 16 + mvy  # half-pel luma units
                if (t >> 4) & 1:
                    self._mc_mb(pool, origin, dst, ref, plane_off, tx, ty)
                else:
                    self._mc_residual_mb(pool, origin, dst, ref, plane_off, tx, ty)

    def _intra_mb(self, pool, origin, dst):  # fn_801FE6D8
        m = self.mem
        for p, pl in enumerate(self.planes):
            S = pl.stride
            for boff, poff in pl.mb_blocks:
                o = origin[p] + 2 * boff
                c, t = m[o], m[o + 1] & 0xF
                q = dst[p] + poff
                if t == 0:
                    top = c if m[o - 2 * S + 1] & 0x77 else m[o - 2 * S]
                    left = c if m[o - 1] & 0x77 else m[o - 2]
                    right = c if m[o + 3] & 0x77 else m[o + 2]
                    bot = c if m[o + 2 * S + 1] & 0x77 else m[o + 2 * S]
                    smooth_block(pool, q, pl.pw, c, top, bot, left, right)
                else:
                    self._texture_block(pool, q, pl.pw, c, t, p)

    def _mc_mb(self, pool, origin, dst, ref, plane_off, tx, ty):  # fn_801FCA28
        case = ((tx & 1) << 1) | (ty & 1)
        for p, pl in enumerate(self.planes):
            src = ref + plane_off[p] + (ty >> (pl.vs + 1)) * pl.pw + (tx >> (pl.hs + 1))
            for _, poff in pl.mb_blocks:
                blk = mc_block(pool, src + poff, pl.pw, case)
                q = dst[p] + poff
                for r in range(4):
                    pool[q + r * pl.pw:q + r * pl.pw + 4] = bytes(blk[4 * r:4 * r + 4])

    def _mc_residual_mb(self, pool, origin, dst, ref, plane_off, tx, ty):  # fn_801FE574
        m = self.mem
        case = ((tx & 1) << 1) | (ty & 1)
        pw0 = self.planes[0].pw
        win = ref + (tx >> 1) - 32 + ((ty >> 1) - 16) * pw0
        for p, pl in enumerate(self.planes):
            src = ref + plane_off[p] + (ty >> (pl.vs + 1)) * pl.pw + (tx >> (pl.hs + 1))
            for boff, poff in pl.mb_blocks:
                t = m[origin[p] + 2 * boff + 1] & 0xF
                q = dst[p] + poff
                if t == 6:
                    self._texture_block(pool, q, pl.pw, 0, 6, p)
                elif t == 0:
                    blk = mc_block(pool, src + poff, pl.pw, case)
                    for r in range(4):
                        pool[q + r * pl.pw:q + r * pl.pw + 4] = bytes(blk[4 * r:4 * r + 4])
                else:
                    self._residual_block(pool, q, src + poff, pl.pw, t, win, pw0, p, case)

    def _residual_block(self, pool, q, src, pw, t, win, pw0, p, case):  # fn_801FD844
        acc = [0] * 16
        state = [0]
        for _ in range(t - 1):
            coef, vec = self._basis_ref(pool, state, win, pw0, p)
            for i in range(16):
                acc[i] += coef * vec[i]
        mean_acc = sum(acc) >> 4
        pred = mc_block(pool, src, pw, case)
        mean = (sum(pred) + 8) >> 4
        d = [x - mean for x in pred]
        sh = self.basis_shift
        off = ((self._dc_escape(self.dc_rd[p]) >> self.dc_shift) << sh) - mean_acc
        k = self._dc_escape(self.dc_rd[p]) >> self.dc_shift
        coef = DIV[max(d) - min(d)] * k
        for r in range(4):
            o = q + r * pw
            for i in range(4):
                j = 4 * r + i
                pool[o + i] = clip8(pred[j] + ((coef * d[j] + acc[j] + off) >> sh))

    def _basis_ref(self, pool, state, win, pw0, p):  # fn_801FE0B0
        buf, pos = self.raw[p]
        v = (buf[pos] << 8) | buf[pos + 1]
        self.raw[p][1] = pos + 2
        if self.landscape:
            y, x = (v >> 6) & 0x1F, v & 0x3F
            xs, ys = 1 << ((v >> 11) & 1), pw0 << ((v >> 12) & 1)
        else:
            y, x = v & 0x3F, (v >> 6) & 0x1F
            xs, ys = 1 << ((v >> 12) & 1), pw0 << ((v >> 11) & 1)
        o = win + y * pw0 + x
        vec = [pool[o + r * ys + i * xs] >> 4 for r in range(4) for i in range(4)]
        state[0] += self.t_basis.decode(self.basis_rd[p])
        coef = (state[0] + ((v >> 13) & 3)) * RANGE_SCALE[max(vec) - min(vec)]
        if v & 0x8000:
            coef = -coef
        return coef, vec

    def _texture_block(self, out, o, stride, c, t, p):  # fn_801FB7CC
        if t == 6:  # fn_801FB784: raw 4x4 block
            buf, pos = self.raw[p]
            for r in range(4):
                out[o + r * stride:o + r * stride + 4] = buf[pos + 4 * r:pos + 4 * r + 4]
            self.raw[p][1] = pos + 16
            return
        acc = [0] * 16
        state = [0]
        for _ in range(t):
            coef, vec = self._basis(state, p)
            for i in range(16):
                acc[i] += coef * vec[i]
        sh = self.basis_shift
        mean = sum(acc) >> 4
        off = (c << sh) - mean
        for r in range(4):
            q = o + r * stride
            for i in range(4):
                out[q + i] = clip8((acc[4 * r + i] + off) >> sh)

    def _basis(self, state, p):  # fn_801FBB9C
        buf, pos = self.raw[p]
        v = (buf[pos] << 8) | buf[pos + 1]
        self.raw[p][1] = pos + 2
        nw = self.nest_w
        if self.landscape:
            y, x = (v >> 6) & 0x1F, v & 0x3F
            xs, ys = 1 << ((v >> 11) & 1), nw << ((v >> 12) & 1)
        else:
            y, x = v & 0x3F, (v >> 6) & 0x1F
            xs, ys = 1 << ((v >> 12) & 1), nw << ((v >> 11) & 1)
        n = self.nest
        o = y * nw + x
        vec = [n[o + r * ys + i * xs] for r in range(4) for i in range(4)]
        state[0] += self.t_basis.decode(self.basis_rd[p])
        scale = RANGE_SCALE[max(vec) - min(vec)]
        coef = (state[0] + ((v >> 13) & 3)) * scale
        if v & 0x8000:
            coef = -coef
        return coef, vec


# lbl_80217610: next macroblock mode after a mode-change bit.
MB_MODE_NEXT = ((1, 2, 0), (2, 0, 1))

# lbl_804CD348: 0x1000 / n
DIV = [0] + [0x1000 // n for n in range(1, 512)]


def mc_block(pool, src, pw, case):  # lbl_803962D0: fn_801FC398 .. fn_801FC77C
    """Fetch a 4x4 prediction; case bit 1 = half-pel x, bit 0 = half-pel y."""
    if case == 0:
        return [pool[src + r * pw + i] for r in range(4) for i in range(4)]
    if case == 1:
        return [(pool[src + r * pw + i] + pool[src + (r + 1) * pw + i] + 1) >> 1
                for r in range(4) for i in range(4)]
    if case == 2:
        return [(pool[src + r * pw + i] + pool[src + r * pw + i + 1] + 1) >> 1
                for r in range(4) for i in range(4)]
    return [(pool[src + r * pw + i] + pool[src + r * pw + i + 1] + pool[src + (r + 1) * pw + i]
             + pool[src + (r + 1) * pw + i + 1] + 2) >> 2 for r in range(4) for i in range(4)]


def smooth_block(out, o, s, c, t, b, lf, r):  # fn_801FB5EC
    """Interpolate a DC-only block from its four neighbours' DC values."""
    k = 8 * c + 4
    A = (t - b) + (lf - r)
    B = (t - b) - (lf - r)
    P, Q, R = k + A, k + B, k - B
    tl, tr = t + lf - 2 * c, t + r - 2 * c
    bl, br = lf + b - 2 * c, b + r - 2 * c
    rows = (
        (tl + P, (t - lf) + P, (t - r) + Q, tr + Q),
        (P - (t - lf), k - br, k - bl, Q - (t - r)),
        (R - (b - lf), k - tr, k - tl, (k - A) - (b - r)),
        (bl + R, (b - lf) + R, (b - r) + (k - A), br + (k - A)),
    )
    for y in range(4):
        q = o + y * s
        for x in range(4):
            out[q + x] = clip8(rows[y][x] >> 3)


# --- frame sequencing ------------------------------------------------------


def yuv_to_rgba(frame: bytes, width: int, height: int) -> bytes:
    """Planar 4:2:0 YCbCr to RGBA with full-range BT.601 (JPEG) maths."""
    try:
        import numpy as np
    except ImportError:  # pure Python fallback (slow)
        np = None
    cw, ch = width // 2, height // 2
    if np is not None:
        a = np.frombuffer(frame, np.uint8)
        Y = a[:width * height].reshape(height, width).astype(np.float32)
        U = a[width * height:width * height + cw * ch].reshape(ch, cw).astype(np.float32)
        V = a[width * height + cw * ch:width * height + 2 * cw * ch].reshape(ch, cw).astype(np.float32)
        U = U.repeat(2, 0).repeat(2, 1) - 128
        V = V.repeat(2, 0).repeat(2, 1) - 128
        rgb = np.stack([Y + 1.402 * V, Y - 0.344136 * U - 0.714136 * V, Y + 1.772 * U, np.full_like(Y, 255)], -1)
        return np.clip(rgb + 0.5, 0, 255).astype(np.uint8).tobytes()
    out = bytearray(width * height * 4)
    for y in range(height):
        for x in range(width):
            Yv = frame[y * width + x]
            u = frame[width * height + (y // 2) * cw + x // 2] - 128
            v = frame[width * height + cw * ch + (y // 2) * cw + x // 2] - 128
            o = 4 * (y * width + x)
            out[o] = clip8(int(Yv + 1.402 * v + 0.5))
            out[o + 1] = clip8(int(Yv - 0.344136 * u - 0.714136 * v + 0.5))
            out[o + 2] = clip8(int(Yv + 1.772 * u + 0.5))
            out[o + 3] = 255
    return bytes(out)


def decode_frames(blocks, width: int, height: int, hsamp: int = 2, vsamp: int = 2):
    """Decode (block_index, frame_type, payload) video packets in stream order
    and yield (block_index, display_index, yuv_bytes) in display order.

    Reference handling follows fn_801ADDE0: I and P frames become the newest
    reference (P predicts from the previous one); B frames predict from the
    two newest references and are not kept.
    """
    dec = Decoder(width, height, hsamp, vsamp)
    fs = dec.frame_size
    nbuf = 3
    pad = 0x80000
    pool = bytearray(pad + nbuf * fs + pad)
    newest = older = None  # buffer indices
    pending = {}
    current_block = None
    for blk, ftype, payload in blocks:
        if blk != current_block:
            for idx in sorted(pending):
                yield current_block, idx, pending[idx]
            pending = {}
            current_block = blk
        disp = struct.unpack_from(">I", payload, 0)[0]
        body = payload[4:]
        out = next(i for i in range(nbuf) if i not in (newest, older))
        o = pad + out * fs
        if ftype == 0x10:
            dec.decode_intra(body, pool, o)
        elif ftype == 0x20:
            if newest is None:
                raise ValueError("P frame before any I frame")
            dec.decode_inter(body, pool, o, pad + newest * fs, o)
        elif ftype == 0x30:
            if older is None:
                raise ValueError("B frame without two references")
            dec.decode_inter(body, pool, o, pad + older * fs, pad + newest * fs)
        else:
            raise ValueError(f"unknown frame type {ftype:#x}")
        pending[disp] = bytes(pool[o:o + fs])
        if ftype != 0x30:
            older, newest = newest, out
    for idx in sorted(pending):
        yield current_block, idx, pending[idx]
