# Boos

35 Boos are loose in the mansion once Luigi has [let them out of the Storage Room](The-Storage-Room.md). The table `telesa` in the mansion map has one
row for each, in room order.

| No. | Boo | HP | Starts in | Room no. |
|---|---|---|---|---|
| 1 | PeekaBoo | 40 | Butler's Room | 0 |
| 2 | GumBoo | 40 | Hidden Room | 1 |
| 3 | Booigi | 40 | Fortune-teller's Room | 3 |
| 4 | Kung Boo | 40 | Mirror Room | 4 |
| 5 | Boogie | 40 | Laundry Room | 5 |
| 6 | Booligan | 80 | Kitchen | 8 |
| 7 | Boodacious | 80 | Dining Room | 9 |
| 8 | Boo La La | 60 | Ball Room | 10 |
| 9 | Boohoo | 50 | Billiards Room | 12 |
| 10 | ShamBoo | 50 | Projection Room | 13 |
| 11 | GameBoo | 50 | Storage Room | 14 |
| 12 | Boomeo | 40 | Conservatory | 21 |
| 13 | Booregard | 100 | Rec Room | 22 |
| 14 | TurBoo | 50 | Nursery | 24 |
| 15 | Booris | 100 | The Twins' Room | 25 |
| 16 | Boolivia | 100 | Sitting Room | 27 |
| 17 | Boonita | 100 | Guest Room | 28 |
| 18 | Boolicious | 30 | Master Bedroom | 33 |
| 19 | TaBoo | 50 | Study | 34 |
| 20 | BamBoo | 30 | Parlor | 35 |
| 21 | GameBoo Advance | 30 | Wardrobe Room | 38 |
| 22 | Bootha | 50 | Anteroom | 39 |
| 23 | Boonswoggle | 100 | Astral Hall | 40 |
| 24 | LimBooger | 100 | Nana's Room | 46 |
| 25 | Mr. Boojangles | 50 | Tea Room | 47 |
| 26 | UnderBoo | 150 | Armory | 48 |
| 27 | Boomerang | 300 | Telephone Room | 50 |
| 28 | Little Boo Peep | 100 | Safari Room | 52 |
| 29 | TamBoorine | 200 | Ceramics Studio | 55 |
| 30 | Booscaster | 300 | Clockwork Room | 56 |
| 31 | Bootique | 300 | The Artist's Studio | 57 |
| 32 | Boolderdash | 150 | Cold Storage | 61 |
| 33 | Booripedes | 100 | Cellar | 63 |
| 34 | Booffant | 300 | Pipe Room | 66 |
| 35 | Boo B. Hatch | 200 | Breaker Room | 67 |

- Together they have 3,600 HP.
- "Starts in" is the room the Boo is first assigned to (`init_room`). All of
  them have the same waiting time before moving to another room
  (`next_room_wait`, 600).
- When a Boo gets away, the game remembers its remaining HP, so damage is not lost.
  A [save file](Toad-and-Saving.md) does not keep it: after loading, every free Boo is
  back at full HP in the room it starts in.
- **Catch them with the lights on.** In a lit room a Boo within 300 units loses 1 HP
  every 2 frames. In a dark room it is 1 HP every 27 frames, about 13 times slower.
  Farther away, both get slower. In the dark, its top speed is also four times as
  high, or five times when it is nearly out of HP. It never drops below 1 HP there
  and cannot be caught.
- Turning the light on ends all of that at once. A Boo stuck at 1 HP that is still
  being pulled is then caught right away.
- **Each Boo brings a fake,** and moves to another piece every 30 seconds in a lit room. See [how Boos hide](How-Boos-Hide.md).
- **Look under the tablecloths.** A Boo under a cloth ignores knocking. Pull the cloth off and it comes out by itself; see
  [Tablecloths and sheets](Tablecloths-and-Sheets.md).
- **The 50th Boo pays out.** The moment it is caught, a gold diamond
  (`rdiamond`) appears next to Luigi. It is worth 20,000,000 G. Unlike other
  gold diamonds, which vanish after 30 seconds, this one stays.
- **Two gates count your Boos:** 20 for the Balcony and 40 for the Secret Altar. See [the Boo gates](The-Boo-Gates.md).
- Each Boo has four things to say. Which one you get depends on a counter that
  stops at the fourth.

Boolossus and the Boos it splits into are separate and are not in this table.

**Where this comes from:** `telesa` in `Map/map2.szp`; `event53` (the script
that picks the message by Boo number); `TelesaRecord_Init` (`0x800C44A8`),
`TelesaRecord_SaveHpAndDetach` (`0x800C4DDC`),
`SaEnTelesa_DrainHp`, `SaEnTelesa_UpdateSpeedParams`,
`SaEnTelesa_IsCatchableByVacuum` and `SaEnTelesa_OnDespawn`. We tested the
light rule and the 50th Boo in an emulator with the USA version, by releasing a
Boo in the Foyer and setting the light and the Boo count ourselves.
