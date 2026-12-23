# Upside-down tiles

Two rooms have special tiles that turn Luigi upside down. He then walks on the ceiling. The game calls these tiles `omark`.

| Room | On the floor | On the ceiling |
|---|---|---|
| Tea Room | 1 | 1 |
| Cellar | 2 | 2 |

In the Cellar, both floor tiles lie under a [heap of dust](Dust.md). The vacuum has to remove it first.

## How they work

- **Stepping on a tile is enough.** No button is needed.
- **A floor tile sends Luigi up, a ceiling tile sends him down.** The fall from the ceiling takes under a second and costs no HP.
- **A floor tile works only on the way up.** Up on the ceiling, Luigi can walk above it as often as he likes and nothing happens. To get down, he needs
  a ceiling tile.
- **A [mirror](Game-Boy-Horror.md#going-home-through-a-mirror) also ends it.** The trip to the Foyer puts Luigi back on his feet.

## What Luigi can do up there

| | |
|---|---|
| Walk | yes. The stick works as on the floor |
| Vacuum | yes |
| Look through the Game Boy Horror | yes |
| Use a door | no. He must come down first |

## What was tested

In an emulator, with the USA version. Our program put Luigi on or beside the tiles. All three floor tiles sent him up. One ceiling tile in each
room brought him down when he walked onto it. On the ceiling we walked in all four directions, ran the vacuum and opened the scan view. Walking
along the edges of both rooms and pressing A did not lead out.

Only read from the code: the rule for doors, and that the mirror trip turns Luigi back. The second ceiling tile in the Cellar was not tried.

**Where this comes from:** `Player_UpdateKnock` (`0x800B2F98`), which switches the state, `Player_UpdateFrameStatus` (`0x800B1BD4`),
`Player_UpdateDoorAndRoomChange`, `Player_UpdateMirrorWarp` (`0x800B7610`), and the six `omark` rows of `furnitureinfo` in `Map/map2.szp`.
