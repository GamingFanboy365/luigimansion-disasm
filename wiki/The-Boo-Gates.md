# The Boo gates

Twice in the game the Boos themselves decide whether Luigi may go on. If he has not caught enough of them, he is blown all the way back to the Foyer.

| Gate | Boos needed | Who is waiting |
|---|---|---|
| in front of the door to the Balcony | 20 | a see-through Boo that calls itself the mysterious power of the Boos |
| in front of the Secret Altar | 40 | King Boo |

## At the Balcony

The first time, the Boo has a lot to say. It explains that the wish of all Boos for a nice painting of a fool is what created it, that there used to be 20 Boos in this
part of the mansion, and that every catch makes its power weaker. Luigi is lucky: it is a full moon tonight, so he is only sent home.

On every later visit it keeps it short: "Just try to get all 20 of us if you can, dunderpate!"

## At the Secret Altar

King Boo makes a mistake first. "White gloves! A cute little moustache! Soft shoes! How did you get out of my...?" He takes Luigi **for Mario**, until he sees the green
clothes. Then he refuses to give up his favourite decoration, notices the vacuum, and calls the other Boos for help.

From the second visit on he only counts who is left to help him:

| Boos caught | What he says |
|---|---|
| 35 or fewer | "The five of us will take a deep Boo breath..." |
| 36 | "The four of us..." |
| 37 | "The three of us..." |
| 38 | "What?! Just two of us left?! No matter!" |
| 39 | "What?! Just one of us left?! No matter!" |
| 40 or more | nothing, the way is free |

So he only counts right from 35 on. With 20 Boos caught he still says five.

## Good to know

- **Being blown away costs nothing.** Luigi keeps all his HP and is put down in the Foyer.
- **It happens every time.** The Boos do not get tired of it.
- **With enough Boos you may never see the gate.** Farther back on the way to each gate there is a spot where the game counts silently. If the number is right, the gate is
  switched off for good before Luigi gets there.
- **After Boolossus** the Balcony gate does not stop Luigi any more, whatever the count.

How many Boos there are and where they start is on the page about [Boos](Boos.md).

## What nobody hears

- **Three more sets of insults.** The Balcony Boo was meant to say something different after 10, 15 and 19 catches. The lines are all there: "pinhead", "oaf" and
  "chucklehead" in one set, "clod", "lamebrain" and "dope" in the next, "ninny", "numskull" and "chowderhead" in the last. But the script sends every number below 20 to the
  same answer. A note at the top says that they decided not to use the others.
- **In Japanese there was nothing to miss.** All four short speeches are word for word the same there. Only the English version has a new insult for each. The Japanese Boo is also
  much more polite. It starts with 「ハーイ、こんばんは。」, "Hi, good evening."
- **King Boo's limits were different once.** Notes beside his five answers say "fewer than 20", "20 to 24", "25 to 29", "30 to 33" and "34". That looks like an older plan in which
  35 Boos were enough.

## What was tested

In an emulator, with the USA version. The number of Boos was set by a small program of ours, and Luigi was put in front of the gates.

- **Balcony:** with 0 and 19 Boos he was sent to the Foyer, with 100 HP before and after. With 20 nothing happened.
- **Secret Altar:** with 19, 20, 35, 36, 37, 38 and 39 Boos he was sent back, and every answer in the table was read from the screen. With 40 he could stay, in two games.
- **The silent counts:** 19 and 39 did nothing, 20 and 40 switched the gates off, in two games each. The Balcony gate then stayed quiet.

The rule about Boolossus is read from the script.

**Where this comes from:** the scripts `event85` (Balcony), `event73` (Secret Altar), `event96` and `event16` (the silent counts). The command `CHECKTELESA` compares the number of
Boos. The marks are 2 and 77 (gates off), 84 (met before) and 81 (Boolossus beaten).
