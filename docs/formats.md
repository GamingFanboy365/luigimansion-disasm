# File formats

Decoders live in [`tools/formats/`](../tools/formats). Each script's
docstring documents the byte layout. Everything here is worked out from the
game's own files and `main.dol`; where public documentation was used to
get started, it is named, and every claim was checked against the data.

Counts are files on the USA disc, including files inside archives.

## Containers and compression

| Format | Files | Status | Tool | Notes |
|---|---|---|---|---|
| Yay0 (`.szp`) | 480 | **Done** | `yay0.py` | Output byte-identical to decomp-toolkit on all 480 files. |
| RARC (`.arc`, `.mdl` outer, `.szp` inner) | 36 + 480 | **Done** | `rarc.py list/extract` | Listing matches decomp-toolkit. |

## Audio and video

| Format | Files | Status | Tool | Notes |
|---|---|---|---|---|
| H4M / HVQM4 1.3 (`.h4m`) | 1 | Container **done**, audio **done**, video *todo* | `h4m.py info/audio/dump` | `Movie/pikminS.h4m`: 640x480, 3669 frames at 29.97 fps, 123 GOPs (I + 29 P each). Audio format 4 = AFC ADPCM, 32 kHz stereo, 122.42 s (exactly the video length). |
| AFC stream (`.afc`) | 2 | **Done** | `afc.py` | `Stream/TMOpen.afc`, `Stream/TMansion.afc`, 44.1 kHz stereo. |
| AW wave bank (`.aw`) | 4 | *todo* | | Raw sample data; offsets come from the bank descriptions in `JaiInit.aaf`. |
| AAF audio init (`.aaf`) | 1 | *todo* | | JAudio init: bank and wave-system tables. |

### H4M reverse-engineering notes

- Header and block layout were first described by the MultimediaWiki
  [H4M page](https://wiki.multimedia.cx/index.php?title=H4M). Every field
  was checked against `pikminS.h4m`. That page lists audio format 4 as
  "DPCM"; in this game it is AFC ADPCM.
- **Audio codec, from main.dol.** The stream has 9-byte frames with
  low-entropy header bytes every 9 bytes (and an 18-byte period:
  left/right). The header's nibble ranges (shift 0-12, index 0-15) match
  JAudio AFC. The coefficient table was found in `.data` at `0x8038F080`,
  followed by the signed nibble table at `0x8038F0C0`. The function that
  reads them (`0x8019426C`) gives the exact arithmetic: 16-bit wrap
  (`extsh`), no clamping, and a ping-ponged history pair per channel.
- Validation: decoded stereo channels correlate at 0.89, and the decoded
  length equals the video length to the sample.
- **Video (todo):** packets are dumped one file per frame
  (`h4m.py dump`). Next step: locate the HVQM4 decoder in main.dol (it
  sits near the movie player that opens `/movie/pikminS.h4m`) and
  document the I/P frame bitstream from it.

## Textures and models

| Format | Files | Status | Tool | Notes |
|---|---|---|---|---|
| BTI (`.bti`) | 1342 | **Done** | `bti.py info/png`, `gxtexture.py` | All GX formats: I4, I8, IA4, IA8, RGB565, RGB5A3, RGBA8, C4, C8, C14X2, CMPR. Checked visually. |
| J3D model (`.bmd`, `J3D2bmd2/3`) | 108 | *todo* | | JSystem chunked model. |
| J3D animations (`.bck`, `.btk`, `.bpk`, `.brk`) | 137 | *todo* | | JSystem chunked animations. |
| LM model (`.mdl`, magic `04 B4`) | 679 | *todo* | | Game-specific model format. |
| Room model (`.bin`, starts `02 "room"`) | 609 | *todo* | | Game-specific scene-graph format. |
| Texture palette (`.txp`) | 109 | *todo* | | |
| Collision (`.mp`, `col.mp`) | 14 | *todo* | | |

## Game data

| Format | Files | Status | Tool | Notes |
|---|---|---|---|---|
| JMP tables (`map*/jmp/*`, `map*/path/*`) | ~640 | **Done** (field names partial) | `jmp.py dump/names` | Name hash `h = ((h << 8) + byte) % 33554393`, confirmed by 35 names found verbatim in main.dol. 45 of 226 field hashes named. |
| Animation keys (`.key`, `.bas`, `.anm`) | 2316 | *todo* | | |
| Parameters (`.prm`) | 378 | *todo* | | |
| Cutscene (`.scd`, `.sco`, `.pcr`, `.tmb`, `.cmn`) | ~1000 | *todo* | | |
| Text (`.txt`, `.csv`) | 188 | Plain text | | Shift-JIS / ASCII. |
| 2D layout (`.blo`, `SCRN`), font (`.bfn`, `FONT`) | 29 | *todo* | | JSystem J2D. |

### JMP field names

`tools/formats/jmp_names.txt` holds every known name. A name is only
added with evidence:

1. it appears verbatim as a string in `main.dol`, or
2. it is 3 bytes or shorter (the hash is then the raw value, so the
   inversion is unique), or
3. other evidence, such as code in main.dol reading that field.

Dictionary attacks on longer names give many chance collisions (the
modulus is only ~2^25), so matches from them are **not** accepted.
Structural hints are recorded without guessing names. For example, room
fields `0x040B0C9 / 0x040B0BE / 0x040B0B9` differ by `'r'-'g'` and
`'g'-'b'`, so they are an `...r / ...g / ...b` colour triple.
