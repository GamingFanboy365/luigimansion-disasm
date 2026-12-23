# Speedy Spirits

The fifteen blue ghosts hide in furniture, carry a fortune and never fight back. Each one gives you a single chance, and there are more ways to lose
it than you might think. Where each one hides is listed under [ordinary ghosts](Ordinary-Ghosts.md#speedy-spirits), and what the treasure is worth
under [treasure and rank](Treasure-and-Rank.md#blue-ghosts-and-gold-mice).

## Coming out

He comes out when Luigi [shakes the right object loose](When-Ghosts-Come-Out.md#ghosts-in-furniture) in a dark room. For a little over a second (34
frames) he stands there, looks at Luigi and appears. The flashlight does nothing to him yet. Then he is off.

He has no attack, and touching him doesn't hurt. He also has no patience to run out: he keeps running as long as Luigi is in the room.

## Which way he runs

He runs from the **direction of the flashlight**, not from the light itself. He knows where it points even while it is off.

| Where the flashlight points | What he does |
|---|---|
| roughly toward him, a little to one side | runs sideways, away from the beam, to the side where he already is |
| exactly at him | backs straight away, with half the force |
| away from him (he is within 45° of the opposite direction) | runs straight away from Luigi |

He goes back to running sideways as soon as the flashlight comes within 90° of him. So if you turn after him, he keeps sliding out of the beam on the
same side.

**After 10 seconds of running sideways he changes his plan.** For the next 10 seconds he splits the room into four quarters and runs from one to the
next, never into the one where Luigi is. After that he runs straight away again.

He is much faster than Luigi: up to 90 units per frame, five times [Luigi's running speed](Luigis-Moves.md#how-fast-he-is). Only the walls hold him back. Chasing him is no use.

## Get close before you light him

The light [stuns him](Flashlight.md#distance-matters) like other ghosts, for up to 25 frames. The same number is also the limit for keeping the light
on him. If it stays on him longer, he fades away, and he doesn't come back. Both shrink with the distance:

| Distance | Longest time in the light | In the [Hidden Mansion](Hidden-Mansion.md) |
|---|---|---|
| 100 units or less | 25 frames | 12 frames |
| 200 | 16 frames | 8 frames |
| 300 | 8 frames | 4 frames |
| 400 or more | 1 frame | 1 frame |

**So the flashlight is a danger from across the room.** At 400 units or more, two frames in the light are enough to lose him for good. Go close first,
and start the vacuum the moment he stops. If you only brush him with the light and he recovers, nothing is lost and he runs on.

## Catching him

He has 10 HP. With a steady pull in the right direction that takes about 2 seconds. Only the opening costs him HP faster, which is why the Hidden
Mansion takes all 10 HP [right away](Hidden-Mansion.md#what-it-means-in-play). He pulls harder than most: as hard as a Blue Twirler, and twice as hard
as a Purple Puncher. You have to pull within [50° of the right direction](Vacuum-and-Damage.md#pulling-the-right-way).

The treasure only falls when the vacuum has swallowed him. It is the same every time and has nothing to do with luck.

## When the chance is gone

| What happens | Is he gone for good? |
|---|---|
| You catch him | yes, and he leaves the treasure |
| The light stays on him too long | **yes,** without treasure |
| He [breaks free of the vacuum](Vacuum-and-Damage.md#how-a-ghost-gets-away) | **yes,** without treasure |
| The room lights up, even while he is out and running | **yes,** without treasure |
| Fire, water or ice hits him twice | **yes,** without treasure |
| Luigi leaves the room | no, he goes back into hiding |

- **Other ghosts can start over; he can't.** A Gold Ghost that breaks free comes back later. A Speedy Spirit that got away is written down in the same
  place as one that was caught, and is never sent again.
- **Don't clear the room first.** He [doesn't count](Lighting-Rooms.md#rooms-with-groups-of-ghosts) as one of the ghosts that keep a room dark. When
  the last of the others is caught, the light goes on and he vanishes.
- **Fire, water and ice are no shortcut.** One hit shocks him for 50 frames and takes about 5 HP. While that lasts, the vacuum can't hold him. The
  second hit finishes him, and nothing falls.

## The dog house

The dog house in the [Boneyard](Rooms.md) carries the same kind of mark as the fifteen hiding places, with the letter for the blackout. But no ghost
in the tables belongs to it. It looks like a sixteenth hiding place that was never filled. That is our reading; the game doesn't say it.

## What was tested

In an emulator, with the USA version, mostly with the one in Nana's Room. We held Luigi at a fixed distance:

- **Light from 500 units:** he stopped and recovered a few times. Then the light lay on him for two frames in a row, and he was gone.
- **Light from 110 units:** he was gone after 26 frames.
- **Running:** the fastest we saw was 91 units per frame, with the flashlight off.
- **Touching:** Luigi was put on top of him and lost no HP.
- **Leaving the room** sent him back into hiding, still waiting for Luigi.

The fifteen hiding places and the lit rooms were [tried for other pages](When-Ghosts-Come-Out.md#what-was-tested). The rest is read from the code, for
example the 10 seconds, breaking free, and fire, water and ice.

**Where this comes from:** the running is the class `EnAtkEscape`, with `EnAtkEscape_ExecMogakuA` (`0x800D7CD8`), `EnAtkEscape_ExecFlee`
(`0x800D8130`), `EnAtkEscape_ExecEvade` (`0x800D8360`) and `EnAtkEscape_CalcEvadeDir` (`0x800D84E0`). The ghost is `EnItemObake`, with
`EnItemObake_SpawnTableItem` (`0x800D5450`), `EnItemObake_GotoSt0AOnce` (`0x800D549C`), `EnItemObake_GiveToPlayerAndDespawnOnSubAEnd101`
(`0x800D54D4`) and `EnItemObake_ExecWait` (`0x800D5574`). The light is `EnLight_ExecBind` and `EnLight_CalcBindFrames`; fire, water and ice are
`EnElementBase_TickDamage` with `mTime` 50 and `mDamage` 0.1. The settings are `iyapoo1.prm` to `iyapoo15.prm`, the treasure is the table
`iyapootable`, and the hiding places are `access_name` in `furnitureinfo`. The function names are ours. In the game's files he is `iyapoo`.

See also: [ordinary ghosts](Ordinary-Ghosts.md), [ghosts in the blackout](Blackout-Ghosts.md), [chests and furniture](Chests-and-Furniture.md).
