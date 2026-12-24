# More unused things

The disc still holds things that were made for the mansion and then left out. The tour of the rest is on
[Unused content](Unused-Content.md). This page shows the finds that tell the most about how the game was once planned.

## Every ghost had a figure of its own

When you bring caught [portrait ghosts](Portrait-Ghosts.md) to the Professor, his machine presses them into paintings. In that scene
nearly every ghost looks the same: a plain blue drop with two yellow eyes. King Boo has a figure of his own, and so does Mario.

**The disc has 21 more.** From Lydia to Sir Weston, each ghost has a long, stretched-out figure, ready for the machine:

- The Floating Whirlindas and the twins are two to a figure, the Clockwork Soldiers three.
- Boolossus is a stretched white Boo, Bogmire a thin purple one.
- Neville is the only one without. The blue drop has his number.

All 21 have the same three movements as the blue one. The list the scene uses names the blue drop 22 times, in the Japanese and in the USA version.

## A monster with claws

A creature called `elh` is on the disc, dated 19 June 2001. It is hunched and headless, and its long arms end in points. It can wait, appear, attack, get hurt
and move two ways. It has no colours, so it is all white.

Three glowing balls with lightning inside carry almost the same name: a brown one, a blue one and an icy white one. There are also leftover effects of
this name for fire and ice. So it may have been a monster in several elements, like the
[fire, water and ice ghosts](Fire-Water-and-Ice.md). That part is our guess.

A second enemy is even more complete: a **purple shadow with a huge mouth**, with nine movements, sounds and an attack. The game has no number for
it, so nothing can call it.

## An older Game Boy Horror map

An early version of the map in the [Game Boy Horror](Game-Boy-Horror.md) is on the disc, dated 21 June 2001.

| | Early map | Final map |
|---|---|---|
| Luigi's marker | a small armless doll of Luigi | his head |
| Doors | plain | with a keyhole when locked |
| Keys | one kind | five kinds |
| The mansion | a block at the back is missing | complete |

## Furniture left in the storeroom

45 pieces lie in the files of their rooms, but no room has a place for them.

| Room | What is there |
|---|---|
| Nursery | a teddy bear |
| The Twins' Room | a toy truck with a trailer |
| Projection Room | a gramophone that can move |
| Billiards Room | a striped armchair and a table |
| Mirror Room | an armchair and a round table |
| Guest Room | a bedside table with a lamp |
| Study | a ladder and two empty picture frames |
| Sealed Room | a golden pot |
| Washroom (upstairs) | a toilet, a cabinet, and a dark painting with eyes in it |
| Cold Storage | a round lamp covered in ice |
| Ceramics Studio | jars standing on stools |

One picture in the Billiards Room is unused only in the USA. In Japan it hangs on the wall, [right through another one](Pictures-on-the-Walls.md#two-pictures-on-one-nail).

## Ways nobody walks

Ghosts and other things move along invisible lines drawn into the mansion. There are 355 lines, and **186 of them are never used**.

- **26 lines for balls of fluff** lead from Nana's Room through six hallways to the Tea Room, the Observatory and the Washroom. Today
  [her three balls of wool](Nanas-Knitting.md) stay in her room.
- **16 dances** lie in the Ball Room.
- **An eleventh way for a gold mouse** is in the Safari Room. The game sends [ten](Treasure-and-Rank.md#blue-ghosts-and-gold-mice).
- **Nine ways across the Roof** are for a kind of ghost called `heypo`, the [Ghost Guys](Ordinary-Ghosts.md).
- **The butler** has [26 more](Shivers-Long-Walk.md).

## Movements never seen

- **The Professor** can walk in two ways, and run.
- **Sir Weston** can get dizzy, fall over and get up again.
- **Mr. Luggs** has a second attack and can fly.
- **Chauncey** can be sent flying, look menacing, and get the better or the worst of a fight.
- **Miss Petunia** can hide.

The names of these movements are Japanese. What they look like in the game is in [Movements nobody sees](Movements-Nobody-Sees.md).

## A follower for Luigi

The program has a complete behaviour with the class name `EnPet`. It does one thing: **stay behind Luigi's back**.

- If Luigi can see it, it slips sideways around him until it is behind him again.
- Then it follows, fast when he is more than 250 units away and slowly when he is near.
- Within 150 units it stops, hovers and looks at him.

It never attacks. It has the number 19 in the game's list of behaviours, but none of the 381 kinds of objects uses this number, and no other part of the program
asks for it. What the pet should have looked like, nothing tells. The Japanese version has it too, just as unused.

**It still works.** In an emulator we gave this behaviour to an ordinary ghost, a Purple Puncher, by changing the running game:

- It followed Luigi through the room, 150 units behind his back, bobbing up and down. It caught up within about two seconds when he ran off.
- When he turned around, it flew around him and was behind him again after about 40 frames. It did so every time, as long as there was room.
- With his back to a wall it could not get there. It kept pushing against the wall beside him, in plain view.
- It never hurt him. Even when we put it right on top of Luigi, he lost no HP.
- With the vacuum on, Luigi turned after it again and again and never got hold of it. We did not try to stun it with the light.

## A door to peek through, and a vacuum that gets tired

Two more ideas are nearly finished in the program, and both have pages of their own:

- Luigi could open a door [only a bit and wait](Opening-Doors.md#the-door-you-can-peek-through). It has no button.
- The vacuum had [a tank of its own](The-Element-Meter.md#the-tube-was-made-for-the-vacuum-too) that is always kept full.

## Settings that do nothing

More of this is on a page of its own: [settings that do nothing](Settings-That-Do-Nothing.md).

- **Spooky's bite.** The dog has a file with his settings, but the game looks for it in the wrong folder. It uses the numbers built into the program
  instead. They are the same, except for one: after a bite, Luigi should need 5 [flicks of the stick](How-Ghosts-Attack.md) to get free. The program says 10, and 10 it is: we counted.
- **Hearts.** A table lists 10, 20 and 50 for the three hearts. The game never looks at that column.

## Lines nobody says

| Scene | Line |
|---|---|
| Event 1 | "Aaahhhh!", "... Ugh!" and "Waggawaggawagga!" |
| Event 8 | "Please tell me!" and "All right then! I see! I'll tell you all about it!" |
| Event 85, with the Boos | "Go, loser!!!!", and three more [sets of insults](The-Boo-Gates.md#what-nobody-hears) |

The USA disc also has two finished notices for damaged save files: "File 2 is corrupted. It must be erased." and the same for File 3. No screen shows them.

## Two small differences between Japan and the USA

- **The refrigerator in the Kitchen** has two boxes of cheese. In Japan the label says "Chees". The USA version spells it "Cheese".
- **The Secret Altar** has a door with a spade and crossed bones, with a round golden knob, built into the room in the USA version. In Japan the room itself has no such door.

## What was tested

**The pet:** several runs in the Laundry Room, the Storage Room and the Sealed Room, always with a Purple Puncher.

**The teddy bear still works.** In an emulator we changed one name in the Nursery's list, from the rocking horse `moku24` to `kuma24`. The bear sat there on the floor, with a proper shadow.

The rest is read from the code and data. We drew the models, pictures and movements with our own tools. For everything called unused here, we looked for its name in the program,
in all map tables and in all scripts, and checked how the game builds names and numbers.

**Where this comes from:** the list `EvtActors_PortraitEntries` (the machine), `RoomArc_LoadAnms` (furniture), `Mission_GetPathResource` (the lines),
`MotionTbl_ByObjType` (movements) and the class `AEnDog` (Spooky). The function names are ours. The full list with evidence is in
[unused.md](../docs/unused.md).

See also: [Unused content](Unused-Content.md), [Maps](Maps.md), [Release versions](Release-Versions.md), [Japanese names](Japanese-Names.md).
