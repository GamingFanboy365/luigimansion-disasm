# Furniture that hits back

Most furniture just shakes when Luigi knocks on it. Ten pieces in the whole mansion can hurt him.

| Furniture | Room | HP | When |
|---|---|---|---|
| 4 suits of armor | Armory | 10 | they bring their weapon down, 0.9 seconds after the knock |
| Refrigerator | Kitchen | 10 | the door flies open, 0.6 seconds after the knock |
| Shed (`mono`) | Courtyard | 10 | the same |
| Chandelier | Foyer | 10 | it [falls on him](What-Falls-and-Breaks.md), one time in three when he walks under it, early in the game |
| 3 pieces of training equipment | Rec Room | 5 | they [swing back](Things-That-Wake-a-Ghost.md#biff-atlas-and-his-equipment) |

All of them throw him through the air with [two flips](When-Luigi-Is-Hit.md).

## Where to stand

- **Running away is too late.** Luigi is still busy knocking when the blow comes. We pushed the stick away from the armor and from the
  refrigerator right after the knock, and he was hit both times.
- **Stand at the side.** Only the tip of the weapon or the door counts: it must come within 150 units of him. One suit, knocked on from
  the side, missed him.
- **The first knock is the dangerous one.** The refrigerator did nothing to him the next two times: its door [stays open](Drawers-Doors-and-Lids.md). After a longer walk it is shut
  again.
- **The chandelier takes its time.** It hangs for almost 2 seconds after it has come loose and hits about 2.5 seconds later. It hit Luigi
  up to 160 units from its middle, and missed him at 270. He [can run away](What-Falls-and-Breaks.md#what-happens-then).

The Armory has nine suits. Only these four are armed, and they are also the four that [send a ghost](When-Ghosts-Come-Out.md).

## Those that only push

Six cupboards and boxes open just as suddenly, but only shove Luigi aside. He loses no HP.

| Furniture | Room |
|---|---|
| 2 cupboards (`tans`) | Dining Room |
| Box (`obox`) | Mirror Room |
| Cupboard and shelf (`tans`, `htana`) | Parlor |
| Cupboard (`otan01`) | Nana's Room |

## What was tested

In an emulator, with the USA version.

- All four suits, the refrigerator, the shed and the six harmless pieces: our program put Luigi in front of them, and he knocked with the
  A button. Three of the four suits hit him, the fourth missed.
- The chandelier: we made it come loose directly, with Luigi at four distances.
- The training equipment was tested for [another page](Things-That-Wake-a-Ghost.md).

**Where this comes from:** the `move` and `arg0` columns of `furnitureinfo` in `Map/map2.szp`: kind 26 is the armor, kind 20 the
chandelier, kind 19 the equipment, and kind 38 hurts only with a 1 in `arg0`. `Furniture_UpdateAnimHitPlayerAfterSearch` (`0x80035D08`),
`Furniture_UpdateShakeAnimHitPlayerSetFlag` (`0x8003683C`), `Furniture_UpdateFallHitPlayer` and `Furniture_SwingHitPlayer`
(`0x80033800`).
