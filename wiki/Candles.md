# Candles

Many rooms have candles. In some they are only decoration, in others they are the
key to the room. Blowing them out or lighting them can make ghosts, keys and doors
react.

## Rooms where they matter

| Room | Candles | At the start | What to do | What happens |
|---|---|---|---|---|
| Parlor | 6 | burning | put all out | the paintings speak, then three waves of ghosts come |
| Fortune-teller's Room | 12 | out | light all | key 7 appears |
| Mirror Room | 6 | out | light all | the doors unlock |
| Sitting Room | 2 | out | light both | five Gold Ghosts appear |
| Dining Room | 6 | two burning, four out | light the other four | Mr. Luggs appears |
| Astral Hall | 15 | out | light all, then stand in the middle | see below |

A staff note in the script of the Parlor scene says it starts when all candles are
*lit*. The finished game does the opposite.

## Lighting and putting out

- **Fire** from the vacuum lights a candle. By the code, the big shot works
  as well as the steady spray.
- **The vacuum** pulls at the flame of a burning candle and puts it out after a moment.
  It depends on chance, so some last longer than others.
- **Ice** puts them out too. By the code, so does **water**, but only when a drop
  comes close to the flame.
- **A few cannot be put out** at all, such as the two in the Dining Room that
  burn from the start.

## The Astral Hall

Five stands with three candles each surround the middle of the room.

1. **Light all 15 with fire.** They must all burn at the same moment. Luigi can do most
   of it from near the middle by turning around with the fire on.
2. **If Luigi leaves too early, every candle goes out** and he has to start again. Once
   all 15 have burned together, the game remembers it, even if he leaves after that.
3. **Stand in the middle**, within 150 units. A scene plays in which the flames flare up.
   From now on the candles burn for good, and the door to the Observatory leads there.
   Before, it only [led back](Keys-and-Doors.md).
4. **Three waves of ghosts** come, and all doors lock:

| Wave | Ghosts |
|---|---|
| 1 | Ghost Guy, Gold Ghost |
| 2 | Ghost Guy, Gold Ghost |
| 3 | two Ghost Guys, one white Grabbing Ghost |

After the third wave the light comes on and the doors open. Next door,
[the star](Marios-Lost-Things.md) is waiting.

Japan and the USA have the same candles, the same scene and the same rules here.

**Where this comes from:** the tables `objinfo` (the names `fire` and `sfire`),
`observerinfo`, `enemyinfo` and `eventinfo` in `Map/map2.szp`; the scripts of the events
61 and 76; `PECandleMgr_CreateForTool` (`0x80164608`), `PECandle_OnEmitterUpdate`
(`0x80164140`), `PECandle_UpdatePulledByVacuum` (`0x80163D58`),
`CondCandleAllOn_ExecState` (`0x800DCCAC`), `CondCandleAllOff_ExecState`
(`0x800DCD5C`) and `SaEnFood_TriggerEaterAppearByCandles` (`0x8014C46C`).

**What was tested** (Astral Hall, USA version, in an emulator):

- All 15 candles were lit with fire, several times. With 14 burning, nothing happened.
- Leaving with four burning put them all out. Leaving after all 15 had burned did not
  matter: the scene still started.
- Standing 198 units from the middle did nothing. Walking to the middle started the scene.
- All doors locked, the three waves came in this order, and then the light came on and
  the doors opened. We removed the ghosts directly instead of catching them.
- The vacuum and ice each put a candle out. Water did not in nine tries, from different
  distances.

Luigi was placed in the room with a full tank of fire that we kept refilling. The other
rooms are read from code and data.
