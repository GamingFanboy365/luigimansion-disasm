# Asset extractor

`tools/extract_assets.py` converts every file of your own Luigi's Mansion disc
into open formats, using the decoders in `tools/formats/`. It writes only to
the output folder you give it. Game assets must never be committed to this
repository, so keep that folder outside the checkout.

## Usage

```
python3 tools/extract_assets.py DISC_FILES_DIR OUT_DIR
        [--only models,textures,audio,movie,text,anims,raw]
        [--video] [--jobs N] [--limit N] [--no-raw-unknown]
```

- `DISC_FILES_DIR` is the disc's extracted `files/` folder (for example from
  Dolphin's "Extract Entire Disc"). A folder that
  contains `files/`, such as `orig/GLME01`, also works. The tools have no
  disc-image reader, so an `.iso`/`.gcm` must be extracted first.
- `--only` limits the run to some categories. Archives are always unpacked.
  `raw` means "copy files that have no decoder". Leave it out of the list
  to skip those files.
- `--video` also decodes the movie's video into a 1.7 GB `.y4m`. This takes
  about 10 minutes on one core, so it is off by default. Without it, only the
  movie's audio is written.
- `--jobs N` sets the number of worker processes (default: the CPU count).
  `--jobs 1` runs everything in one process.
- `--limit N` processes only the first N disc files, sorted by path. It is
  meant for quick tests.
- `--no-raw-unknown` turns off raw copies. By default, a file with no decoder,
  or whose decoder fails, is copied as it is, so nothing is lost.

`j3d.py` needs numpy, so J3D models need it too. Everything else is plain Python.
With 4 cores, a full USA run (without `--video`) takes about 50 seconds and
writes about 660 MB in 20,700 files.

## What is converted

| Category | Input | Output |
|----------|-------|--------|
| models   | 04B4 `.mdl` (`mdl.py`), J3D `.bmd` (`j3d.py`), room/scene `.bin` (`room.py`) | folder `NAME_EXT/` with `NAME.obj`, `NAME.mtl` and the model's textures as PNG |
|          | collision `col.mp` (`mp.py`) | folder `col_mp/` with `col.obj` and `col.mtl`: floors, walls and ceilings as separate materials, one object per group mask |
|          | old collision `.col` (`misc.py`) | `NAME.col.obj` |
| textures | `.bti` `.tim` (`bti.py`) | `NAME.png` (top mip level) |
|          | fonts `.bfn` (`bfn.py`) | one PNG per glyph sheet |
| audio    | `.afc` streams (`afc.py`) | `NAME.wav` |
|          | `.aw` wave banks (`aw.py`, needs the `.aaf` file one folder up) | folder `NAME/` with one `NNNN.wav` per wave (`NNNN` = wave id, mono 16-bit, the wave's own sample rate) and `waves.json` (format, root key, rate, offset, size, loop points, and the `bank id:program` pairs that use each wave) |
|          | `.aaf` audio init file (`aaf.py`) | `NAME.aaf.json`: command list, wave systems and instrument banks |
|          | `JaiArcS.arc` sequence archive (`jaiseq.py`, needs the `.aaf` file one folder up) | folder `JaiArcS/` with every sequence as stored, `sequences.json`, and one `.mid` per piece of music (timing and notes from the byte code; no instruments) |
| movie    | `Movie/*.h4m` (`h4m.py`) | `NAME.wav`, plus `NAME.y4m` (YUV4MPEG2) with `--video` |
| text     | `.txt` event scripts, `.csv` messages, `.lio`, `CVS/*` | the same name, re-encoded from Shift-JIS to UTF-8 |
|          | event scripts (`text/*.txt` in `Event/eventNN.szp`) | also `NAME.commands.txt`: the commands as `event_script.py list` shows them |
|          | parameter files (`.prm`, `prm.py`) | `NAME.prm.tsv`: one name and value per line |
|          | screen layouts `.blo` (`blo.py`) | `NAME.blo.json`: the tree of pictures, windows and texts |
|          | JMP tables (`jmp/*`, `path/*` in the map archives, `jmp.py`) | `NAME.json` (field list and rows) and `NAME.tsv` |
| anims    | `.key` (`mdl.py`), `.anm` `.tmb` `.clk` (`lmanim.py`), `.txp` (`txp.py`), `.sls` `.slk` (`sls.py`), `.bck` `.btk` `.bpk` `.brk` (`j3d_anim.py`) | `NAME.EXT.json`: the parsed keys or values and the module's text summary |
|          | cutscene files `.cmn` `.pth` `.lig` `.scd` `.sco` (`scene.py`) | `NAME.EXT.json`: settings and keys |
|          | particle effects `.pcr` (`pcr.py`) | `NAME.pcr.json`: every field |
|          | animation sounds `.bas` (`bas.py`) | `NAME.bas.tsv`: one sound per line |
|          | ghost glow `.geb`, cutscene colours `.clr`, gallery places `.pos` (`misc.py`) | `NAME.EXT.json` |
| raw      | everything else, e.g. `opening.bnr` | copied unchanged |

Models are exported in their bind pose. Each material's main texture is the
`map_Kd` in the MTL. If that texture has transparency, it is also the `map_d`.
UVs are flipped to the OBJ convention (v = 1 - v). The OBJ files keep the
game's units and axes (Y up). 04B4 models also get PNGs of textures that no
material uses, and J3D models get all their textures. Animations are not
applied. To pose a model, use the format module's `obj --anim` command.

Files are classified by content first (`RARC`, `Yay0`, `04 B4`, `J3D2`, `J3D1`,
`HVQM4`, the room header, the JMP header) and by extension after that. A Yay0
file that does not hold an archive is decompressed and then classified.

A wave bank has no header: the extractor finds `JaiInit.aaf` in the folder
above `Banks/` and looks up the group with the bank's file name. Looped waves
are written once, with all their samples; the loop points are in
`waves.json`. The manifest row of a bank lists `waves.json` as its output and
gives the wave count in the note. The four banks add 1030 WAV files (54 MB).

## Output layout

The output mirrors the disc. An archive (`.szp`, `.arc`, a `.mdl` that is a
RARC, `Nakamura/gallery.bin`) becomes a folder with the archive's full file
name, and that folder holds the archive's own tree. Nested archives repeat
the pattern:

```
OUT/
  manifest.json, manifest.tsv
  Ending/luigi_V.png                                    BTI texture
  AudioRes/Stream/TMansion.wav                          AFC stream
  AudioRes/JaiInit.aaf.json                             audio init tables
  AudioRes/Banks/LuiSec1_0/0000.wav ... waves.json      one WAV per wave of LuiSec1_0.aw
  Movie/pikminS.wav  (pikminS.y4m with --video)
  Effect/door_bmd/door.obj, door.mtl, door_00_door01.png ...
  Game/game.szp/data/model/luige.arc/luige/model/luige_mdl/luige.obj, luige.mtl, luige_tex0.png ...
  Game/game.szp/data/model/luige.arc/luige/key/kam_wait.key.json
  Iwamoto/map2/room_01.arc/room_01/room_bin/room.obj, room.mtl, room_tex00.png ...
  Map/map2.szp/map2/jmp/characterinfo.json, characterinfo.tsv
  Event/event01.szp/event01/text/event01.txt, event01.commands.txt
  Event/event01.szp/event01/message/message01.csv
```

A model's folder is named `STEM_EXT` (for example `door_mdl` and `door_bmd`), so
models with the same name but different formats do not collide.

## Manifest

`manifest.json` and `manifest.tsv` have one row per input file, archive
members included. Each row has these fields:

- `source`: the disc path. Archive members use `archive:member[:member]`,
  the same form `lmanim.py`, `txp.py` and `sls.py` take.
- `category` and `kind`: the decoder used.
- `status`: `converted`, `archive`, `raw` (copied, no decoder), `skipped`
  (excluded by `--only`/`--no-raw-unknown`) or `error`.
- `outputs`: the files written, relative to `OUT_DIR`.
- `size`, `note` (texture format, audio length, row counts, `Yay0`, ...),
  `error` and `seconds`.

A failed file is reported with the exception and where it was raised. Its raw
bytes are still copied, and the run goes on. A model whose MTL names a texture
that was not written is also reported as an error. The run ends with counts
per category and status, the errors, the number and size of the output files
and the run time.

## Archives inside main.dol

If the disc folder has `sys/main.dol` next to `files/`, the extractor also
scans the DOL's data sections for RARC archives and extracts each one as
`main.dol/rarc_<address>.arc/`. In the USA release this is the boot archive at
`0x8021E000` (title, pause, list and map screens; see
[formats.md](formats.md#data-embedded-in-maindol)).
