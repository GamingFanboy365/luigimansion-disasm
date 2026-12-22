# File formats

Most files on the disc sit inside compressed archives. The tools in
`tools/formats/` read them, and `tools/extract_assets.py` converts a whole disc
at once.

| Ending | What it is | Becomes |
|---|---|---|
| `.szp`, `.arc` | compressed archive, archive | folder |
| `.mdl`, room `.bin`, `.bmd` | models | OBJ with PNG textures |
| `.mp` | [invisible floors and walls](Floors-and-Walls.md) | OBJ |
| `.bti` | picture | PNG |
| `.key`, `.anm`, `.bck` and others | animation | JSON |
| `.aw`, `.aaf` | samples and the audio setup | WAV, JSON |
| `.afc` | recorded music | WAV |
| `.com`, `.bms` | music and sound-effect sequences | MIDI (music only) |
| `.h4m` | movie | WAV and raw video |
| `.prm` | parameters: ghost HP, speeds and so on | TSV |
| tables in `jmp/` | placements, treasure, Boos, rooms | TSV and JSON |
| `eventNN.txt`, `messageNN.csv` | [event scripts](Events.md) and their messages | text |
| `.cmn`, `.scd`, `.lig`, `.pth` and others | [cutscene](Cutscenes.md) cameras, lights and paths | JSON |
| `.bas` | the sounds that go with an animation | table (TSV) |
| `.pcr` | particle effects | JSON |
| `.blo` | screens: the HUD, menus and result pages | JSON |
| `.bfn` | font | PNG |
| `.geb`, `.clr`, `.pos` | the glow of ghosts, colours in cutscenes, places in the gallery | JSON |

You need your own copy of the game; nothing from the disc is in this repository.

**Details:** [formats.md](../docs/formats.md),
[asset_extractor.md](../docs/asset_extractor.md).
