# Game Boy Horror

Luigi's handheld: a scanner, a map, a list and a Boo detector in one.

| Button | What it does |
|---|---|
| X | opens and closes the scan view |
| Y | opens and closes the map |
| Z | opens and closes the list |
| B | closes any of the three |

The map and the list stop the game. The scan view does not. See [the pause menu](The-Pause-Menu.md).

## Scan view

In the scan view, A searches whatever Luigi is looking at. He then says one line.

- **Furniture.** Each of the mansion's 730 pieces of furniture has a line number. The most
  common line is "Looks ordinary... A little TOO ordinary." See
  [searching things](Searching-Things.md).
- **Portrait ghosts.** Search the ghost's heart, not the ghost. Luigi reads its
  thoughts, which hint at how to surprise it. There are 28 entries for this, and a few
  change during the game. See [reading a ghost's heart](Reading-a-Ghosts-Heart.md).
- **Furniture hiding a Boo.** The words "WHAT'S THIS?" and a frame blink for
  4 seconds.

The scan view does not open in the Training Room.

## Going home through a mirror

Search a mirror while Luigi's reflection is showing and he is taken to the Foyer. It
takes 6 seconds, and he is moved after about 4.5 of them. Closing the scan view stops it. It does not start while a
ghost is holding him. If the doors are locked for a fight, the lock is lifted.

[Mirrors](Mirrors.md) that do this are in 17 [rooms](Rooms.md): Hidden Room, Foyer, Billiards Room,
Storage Room, both Washrooms, both Bathrooms, Rec Room, Guest Room, Master Bedroom, Sealed Room,
Wardrobe Room, Armory, Safari Room, Breaker Room and Secret Altar. Those in the Foyer, the
Sealed Room and the Armory are under a cloth that has to come off first. The mirrors in
the Mirror Room and The Twins' Room take you nowhere.

## Map

| Control | What it does |
|---|---|
| Control Stick up/down | changes the floor |
| Control Stick left/right | turns the map |
| C Stick | moves the map |
| A | zooms in and out |

- Rooms you have not seen are dark grey, and rooms you have seen are light grey. A lit
  room takes the colour of [its area](Areas-and-Blackout.md). Most corridors are pale
  green once you have been there.
- Doors that can be locked have an icon: one for locked, one for open.
- A key appears on a locked door when Luigi holds its key. Four doors have their own key
  picture.
- Picking up a key opens the map, zoomed in on the door it fits. That door blinks.

## List

The list has two pages, changed with the Control Stick: treasure and money on one,
[portrait ghosts](Portrait-Ghosts.md) on the other. On the ghost page the C Stick picks
a ghost and A opens its text. Ghosts you have not caught cannot be opened. More on
[the item and ghost lists](The-Item-and-Ghost-Lists.md).

## Boo radar

The lamp appears after the Professor explains it in the lab. It reacts to the nearest
[Boo](Boos.md) in the same room, hidden or not. [Fake Boos](How-Boos-Hide.md) (the balls and bombs) set it
off too.

| Lamp | Meaning |
|---|---|
| Blue | no Boo in this room, or the room is still dark |
| Yellow | there is a Boo in the room |
| Red | the Boo is within 400 units and in front of Luigi |

- "In front" means up to 50 degrees to either side.
- On yellow, the distance alone sets the speed, in any direction. The closer the Boo,
  the faster the lamp blinks and beeps. From 760 units on, it stays at its slowest,
  one beep every 1.3 seconds.
- On red it beeps about 15 times a second, whatever the distance.
- **A quirk:** when a Boo is closer than 380 units but *not* in front, the sum behind
  the speed drops to zero or below. The lamp stays yellow, and the game asks for the
  beep on every single frame, twice as often as on red. So a nonstop beep on yellow
  means: turn around.
- On entering a lit room with a Boo, the radar works normally for 2 seconds.
  Then it blinks yellow at a fixed speed for 4 seconds.
- While Boolossus is split into small Boos, the lamp is always red.
- The beep is silent during events and in menus.

## Calls from the Professor

Twelve events in the mansion are calls. Each comes once, except the one after a Boo.

| Call | When |
|---|---|
| Portrait ghosts | near one upstairs spot, after the key to door 33 |
| "Come back to the lab" (three calls) | after picking up the keys to doors 3, 42 and 59 |
| Fire, water and ice medals | after picking up each medal |
| The Boos escape | after they have scattered from the hatch in [the Storage Room](The-Storage-Room.md) |
| Ghosts that grab | when the light goes on in the Bathroom (1F), whether or not a ghost has grabbed Luigi |
| Blackout | after the lightning strike |
| Boo caught | after every numbered Boo |
| The end | after picking up King Boo's crown, see [bringing Mario home](Bringing-Mario-Home.md) |

**Where Luigi is does not matter** for the medals, the grabbing ghosts, the Boos and the end: the Professor rings wherever
Luigi happens to be. The call about portrait ghosts waits until Luigi is within 200 units of one spot upstairs.

The Boo call also saves the game. What he says depends on how many Boos Luigi has:

| Boos | The Professor |
|---|---|
| 1 | congratulates Luigi and says that lighting all the rooms is the fastest way to find the Boos |
| 2 to 4, 6 to 15 | one of 8 lines of praise |
| 5 | a line of praise, and after saving "You've already found five Boos!" and a tip to splash some water on his face in the Washroom |
| 16 to 25 | one of 10 lines, 4 of them with a tip |
| more than 25 | one of 15 lines, 4 of them with a tip |

The four tips: only Boos appear where Luigi is looking, so walk up to other ghosts backward; water the plants; the small ghosts
come from Van Gore's paintings; water beats fire, fire beats ice, ice beats water.

## Leftovers

The scan screen has a picture of a Boo and one of a key, placed at its centre. The game
hides both when the screen loads, and no code shows them again.

The mirror trip and the radar were also tried in an emulator: the colours, the 400
units, the 50 degrees and the beep rates. For the radar we moved a stand-in Boo around
Luigi and counted beeps, but did not listen to them. The rest is read from the code. The
call "The Boos escape" is the second half of the escape scene; we followed it twice, from the open hatch to the Lab.

Seven calls were set off in an emulator, by switching on their marks or, for the Bathroom, its light. All of them came. The six that need no
place came while Luigi stood in the Foyer or upstairs. We tried the Boo call with 1, 3, 5, 20 and 30 Boos on the counter; the first
Boo had its long text, the others a line each.

**Where this comes from:** scan view `Player_UpdateInput` (`0x800B2084`),
`PlayerExamine_Update` (`0x80085D00`), `event77` and `event78`; mirror
`Player_UpdateExamine` (`0x800B2DE8`) and `Player_UpdateMirrorWarp` (`0x800B7610`); map
`MapScreen_CalcRoomStates` (`0x8002A260`) and `MapScreen_SetupMansionMap`
(`0x8002967C`); list `ListScreen_Run` (`0x8005232C`); radar `GameHud_CalcRadarLevel`
(`0x8003C9F0`) and `GameHud_UpdateRadar` (`0x8003CFC0`); calls in events 11, 12, 15, 29,
42, 44, 54, 69, 70, 80, 88 and 91; leftover pictures `ster` and `skey` in `gbf_1.blo`,
hidden by `GameHud_Load`.

**Details:** [event_scripts.md](../docs/event_scripts.md),
[format_blo.md](../docs/format_blo.md) (the screens).
