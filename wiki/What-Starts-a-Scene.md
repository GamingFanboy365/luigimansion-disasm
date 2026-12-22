# What starts a scene

A Toad waits until you talk to him. Melody Pianissima waits until you come close. The Professor calls
when he likes. All of these are [events](Events.md), and each one has its own way of
starting. The mansion's table has 95 entries, and there are seven kinds.

## The seven kinds

| Kind | Starts when | Entries | Examples |
|---|---|---|---|
| 0 | its flag goes on, wherever Luigi is | 29 | books, heart messages, the line when a Boo is caught |
| 1 | Luigi is close, looks at it and presses A | 6 | the Toads, Madame Clairvoya, the telescope |
| 2 | Luigi is close and a certain character is there | 10 | Melody Pianissima, Spooky, the twins, Vincent |
| 3 | Luigi is close, even while a door is still opening | 10 | the way up to the roof and down again, Jarvis |
| 4 | Luigi is close, and no door is opening | 13 | meeting the Professor for the first time |
| 5 | Luigi is close. Ends once he walks away | 22 | the [blackout](Areas-and-Blackout.md), its lever, the telephones |
| 6 | Luigi is close, and height counts too | 5 | the two checks how many Boos you have |

"Close" is a circle around a point, with its own size for each entry: 65 units for the smallest, a whole room
for the largest. Luigi must also be in the same room, so nothing starts through a wall.

**Looking at it** means within about 53 degrees to either side. Standing beside a Toad with your
back to him does nothing.

## Other rules

- **Flags.** 68 entries wait for a [flag](Events.md#how-events-start), and 24 are switched off by one.
- **Once or always.** 42 entries play a single time. The others can come back, but most of
  them only after Luigi has left the room.
- **One at a time.** While one of the 87 important ones runs, no other can start. The other eight run in the
  background.
- **Leaving stops it.** Most scenes end if their room goes out of sight. All of them end when
  Luigi's health reaches zero.

## A chain you can watch

[Sir Weston](Catching-Portrait-Ghosts.md) shows how the parts work together:

1. Luigi lights the second fire.
2. Sir Weston sees that both burn and turns flag 89 on.
3. Flag 89 allows event 89, his speech. While he talks, nothing else happens, and fire does not
   hurt him.
4. When the speech is over, he gets up and the fight begins.

## Never used: scenes by the clock

An entry can also have a **time window**: the scene would only start between two points of the play time,
counted in minutes. The code for it is complete and still checked for every event, but all times
in the tables are zero, so no event on the disc uses it.

## What was tested

In an emulator, with the USA version, at two save points. Each case had its own fresh start.

| Luigi | Presses A | Result |
|---|---|---|
| in front, 210 units away, facing it | no | nothing |
| in front, 210 units away, facing it | yes | starts, both times |
| beside it, not facing it | yes | nothing, both times |
| behind it, back turned | yes | nothing (one save point) |
| facing it, but outside the circle | yes | nothing (one save point) |

Sir Weston's chain was also played. The other kinds are read from the code.

**Where this comes from:** `EventMgr_AddEvent` (`0x8002BD00`) picks the kind, `Event_CanTrigger`
(`0x8002B6D4`) checks the flags, `Event_TriggerPlayerInspect` (`0x8002C364`) is the A button,
`Event_CheckPlayTimeWindow` (`0x8002BBC4`) is the clock, and the table is `eventinfo` of map 2.
