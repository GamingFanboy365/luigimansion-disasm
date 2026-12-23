# Smoke, sparks and dust

What the puffs, flames, sparkles and flying specks are made of, how many fit on the screen, and what happens when there are too many.

## Small pictures, many times

A puff of smoke is not a model. It is one small flat picture, drawn many times, always turned towards the camera. A small file says how the
copies fly, grow, change colour and fade. The game has 236 such files for the mansion. Some examples (what they are, we read from their names and
from the place that calls them):

| Name in the game | What it is |
|---|---|
| `candle_moe` | a candle flame |
| `danro_fire`, `danro_hinoko` | the fire in a fireplace, and its sparks |
| `coin_ef` | the glitter of a coin |
| `key_kira` | the sparkle of a key |
| `takarabako` | the glow of a treasure chest |
| `note_harp`, `note_drum` and four more | the notes that rise from the instruments |
| `kpa_moku` | smoke around Bowser |

## Five kinds, five limits

| What | At most at once |
|---|---|
| Smoke, flames, sparkles and flashes | 128 sources with 1,024 specks, plus 1,024 trailing specks |
| Dust: from the vacuum, from impacts, from whirlwinds | 80 clouds with 1,500 specks |
| Fire, water and ice, of the vacuum and of some ghosts | 15 sources with 1,500 specks |
| Glowing lines, for example when a shot hits a wall or a bomb goes off | 768 lines |
| Loose [money](Picking-Up-Money.md) | 200 coins, and 30 bills of each of three kinds |

The first three limits are for the whole mansion as far as it is loaded, not only for the room Luigi is in.

## When it is full

**The newest one is left out.** A new puff simply does not appear, and the old ones stay. If only the specks run out, a source waits
and goes on as soon as others have faded. Nothing breaks, and the game does not slow down because of the limit itself.

**With money it would be worse,** because a coin that finds no free place is lost. That is [hard to reach](Picking-Up-Money.md#the-limit).

## Out of sight

- **In a room that you cannot see, they are not drawn,** but they keep moving.
- **On the map they have a list of their own.** The smoke of the mansion stands still while the map is open, and only the map's sparkles move.
- **They end with the game part.** Nothing of it is saved.

## Not only for show

Most of it cannot touch anything. These can:

- **Water, fire and ice.** The specks themselves hit ghosts and candles. See [fire, water and ice](Fire-Water-and-Ice.md).
- **Bowser's fire.** Each frame the game checks whether a speck has reached Luigi.
- **Dust** is pulled by the vacuum and drifts into the nozzle.

How much dust the vacuum stirs up depends on [the room](Lightning-Breath-and-Scares.md#dust). The heaps in the Cellar are [something else](Dust.md).

## Left over

The program can count the specks and write the numbers on the screen, but nothing switches that on. Ten effects are on the disc that nothing
uses, and a folder called `Effect` holds old copies of pictures the game takes from elsewhere. See [unused content](Unused-Content.md).

## What was tested

Read from the code and data; not yet tried in an emulator. We never saw one of the limits reached.

**Where this comes from:** `ParticleMgr_Init` (`0x8015FA9C`), `ParticleMgr_Emit` (`0x8015FE9C`), which returns nothing when no source is free,
`LPSDynamics_EmitParticles` (`0x8015D1C0`), `LPSDynamics_CheckRoomVisible` (`0x8015F990`), `ParticleMgr_EnterMapMode` (`0x8015FD68`), `Effect_EmitById` (`0x80164F5C`),
`DustMgr_Init` (`0x801303EC`), `ElemPtcl_Init` (`0x8012C234`), `PtclSys_EmitParticle` (`0x80127CDC`), `LineSparkPool_Emit` (`0x8008907C`),
`CoinManager_Init` (`0x80156BA8`), `CoinManager_SpawnGroup` (`0x80157AFC`) and `Bills_CreateAll` (`0x801516DC`). The function names are ours. The files are
described on [this page](../docs/format_pcr.md).

See also: [fireplaces and flames](Fireplaces-and-Flames.md), [leaves in the wind](Leaves-in-the-Wind.md), [cobwebs](Cobwebs.md).
