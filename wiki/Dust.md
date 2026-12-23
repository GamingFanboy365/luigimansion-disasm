# Dust

The mansion is dusty in two ways: every room has a dust level, and the Cellar has eight heaps of dust that block the way.

## Dust in the air

When the vacuum runs, it stirs up dust. How much depends on the room. The levels are listed under
[lightning, breath and scares](Lightning-Breath-and-Scares.md#dust).

The vacuum also pulls down [cobwebs](Cobwebs.md).

## The heaps in the Cellar

All eight heaps of the game are in the [Cellar](Rooms.md). The game calls them `kdust`.

- **They block Luigi.** He stops at the edge. They do not hurt him.
- **Only the vacuum removes them.** Standing in front of them with the flashlight does nothing.
- **Point the nozzle down** with the C Stick. Held straight, it hardly reaches the heap or misses it.
- **Two of them lie on an [upside-down tile](Upside-Down-Tiles.md)**, which sends Luigi to the ceiling. No money or heart came out of the
  two heaps we removed.

### How a heap goes away

1. It shrinks in small steps while the vacuum pulls. The stronger the pull, the faster the steps.
2. Below 60 % of its size it gives up: it makes a sound and falls together by itself in under a second.
3. The way is free.

| Distance from Luigi to the middle of the heap | Time until it is gone |
|---|---|
| 185 units, right at the edge | 70 frames, about 2.3 seconds |
| 300 units | 85 frames, about 2.8 seconds |

### They come back

The game does not remember which heaps are gone. When Luigi goes far enough away, the room is unloaded, and on his return all eight are
back in full size.

## What was tested

In an emulator, with the USA version. Our program put Luigi into the Cellar and removed the two Purple Punchers there first. We walked into
several heaps and vacuumed two. For the way back, we put Luigi in the Foyer and then in the Cellar again.

A heap has 30 steps in the code, but the last 18 are never needed, because it falls together at 60 %.

**Where this comes from:** `SaEnDust_EnterDust` (`0x80125548`), `SaEnDust_UpdateVacuumShrink` (`0x80125660`), `SaEnDust_UpdateCollisionShape`
(`0x801258A0`) the eight `kdust` rows of `characterinfo` and the `omark` rows of
`furnitureinfo` in `Map/map2.szp`.
