# Unused and leftover content (GLME01)

Findings from our own analysis of the USA disc and `main.dol`. Each entry
gives the evidence and the tool or check that produced it. "Not referenced"
means no path, name or format string in `main.dol` (and no other disc file)
leads to the file. It does not prove the data can never be reached, so entries
say how strong the evidence is.

Status key: **confirmed** (checked against the code or data) or **candidate**
(found by a scan, not yet checked in the code).

## Disc layout leftovers

### CVS metadata (confirmed)

30 `CVS/` folders (`Entries`, `Repository`, `Root`) were mastered onto the disc
alongside the game data.

- `CVS/Repository` in the root says `Project/res`.
- `CVS/Root` names a `:pserver:` repository at `/home/cvsproject/project1`.
- The `Entries` timestamps run from 8 Feb 2001 (`Effect/effect.bmd`,
  `Effect/effect.btk`, revision 1.1) to 27 Sep 2001 (`Event/event33.szp`
  r1.38, `Event/event94.szp` r1.17).
- Every file the `Entries` lists is on the disc, so CVS records no removed
  files.
- Two folders have no CVS entry at all: `AudioRes/` and `Movie/`. They were
  probably added outside the repository.

### Files no code or data refers to

Found by `unref` scans: every disc file, including the contents of every
Yay0/RARC archive, was checked against `main.dol`'s strings and path-format
strings (`/Event/event%02d.szp`, `/Nakamura/up%s`, ...).

| Path | Status | Notes |
|---|---|---|
| `Ending/end_ms.bti`, `mes_b.bti`, `mes_g.bti`, `mes_V.bti`, `me_kan.bti`, `ra_A.bti`…`ra_H.bti` | confirmed unreferenced in USA | Japanese-language versions of the ending text. The USA build's table at the ending code names only `Ending/ENGLISH/*E.bti` (`end_msE`, `mes_bE`, `ra_AE`…) plus the language-neutral `h_P00`…`h_P07(G)` and `house_00`. |
| `Ending/mes_b1.bti` | confirmed unreferenced in USA | Japanese caption, roughly "Hmm... reality was harsh." No English version exists on the disc. |
| `Ending/sosite.bti` | confirmed unreferenced in USA | Japanese caption, roughly "And then... a present from the Professor!" No English version on the disc. |
| `Ending/luigi_V.bti`, `luigi_b.bti`, `luigi_g.bti` | confirmed unreferenced in USA | CMPR portraits of Luigi: a two-handed V-sign, a dejected pose holding a flower, and a smiling one-handed V-sign. No path in `main.dol` names them. |
| `Effect/` (whole folder) | confirmed unreferenced | No string contains `Effect/`. It holds early copies of assets that ship elsewhere in other forms: `door.mdl` (100,468 bytes; the shipped `model/door.szp:door/model/door.mdl` is 16,852), `door.key` (642 vs 226 bytes), `door.bmd`/`door.bck`, `effect.bmd`/`effect.btk` (CVS r1.1, Feb 2001), and `hakko.bti`. The loose `hakko.bti` is a smooth radial glow; the shipped `Game/game*.szp:data/hakko.bti` is the same size but noise-textured. |
| `Iwamoto/map1/h_01.bin`, `Iwamoto/map1/h_02.bin` | candidate | `main.dol` names only `/Iwamoto/map1/hakase.arc` in map1. `h_02.bin` exists for map4/map12 (431,328 bytes, and those are referenced); the map1 copy is different (450,208 bytes). |
| `system/system.arc` | candidate | RARC with one file, `tmp/font_12.bfn`. Nothing names `system.arc` or `font_12`. The fonts the game does use come from other archives (`Kawano/res_slct.szp`, `res_save.szp`, ...). |

Not unused, despite no path in `main.dol`:
- `AudioRes/Banks/*.aw`, `AudioRes/Seqs/JaiArcS.arc` and `AudioRes/Stream/*.afc`
  are named inside `AudioRes/JaiInit.aaf`, which the audio system loads.
- `opening.bnr` is the disc banner read by the console menu.

## Game modes (not unused; recorded for reference)

`main.dol` has a table of 8 game modes at `0x8021DB20`. Each entry is a
16-byte name, a 16-bit value and four handler pointers: `BOOT`, `TITLE`,
`MAIN GAME`, `SELECT` (the file-select screen), `OPENING`, `STUFFROLL`,
`ENDING` and `MOVIE`. The top-level loop at `0x8000B7F4` runs the current
mode's first handler, then a per-frame loop (`0x8000B610`), then its last
handler, and then switches to the mode index stored at `0x804D80A0`.

In an emulator run from boot to the first room, `BOOT`, `TITLE`, `SELECT`,
`OPENING` and `MAIN GAME` executed. `STUFFROLL`, `ENDING` and `MOVIE` did not,
which is expected that early in the game.
