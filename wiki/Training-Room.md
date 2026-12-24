# Training Room

Where Professor E. Gadd teaches Luigi to catch ghosts. It has its own
[map](Maps.md) (map 3).

## How a session runs

The first visit is part of the story: the Professor sends Luigi straight in. After that,
"The Training Room" is a choice in the lab menu.

The room goes dark, and ghosts come out of gates in the floor in five waves. A new wave
starts only when the last one is gone, caught or not.

| Wave | Ghosts |
|---|---|
| 1 | 1 |
| 2 | 1 |
| 3 | 1 or 2, equal chance |
| 4 | 1 or 2, equal chance |
| 5 | 5 |

That makes 9, 10 or 11 ghosts: 10 half of the time, 9 and 11 a quarter each. There is
no time limit.

## The ghosts and the gates

- The training ghost (`mgyapoo1`) is a copy of the [Gold Ghost](Ordinary-Ghosts.md) with
  other settings. It has 10 HP, like the Gold Ghost.
- Its attack is a taunt, and its hit damage is 0. A Gold Ghost's is 5.
- It comes close, taunts and fades away. Then it is gone for good: you missed it. If
  Luigi stands still, that takes 7 to 9 seconds.
- There are five floor gates, picked at random. In wave 5 all five open. The ghosts
  appear about a second after the gates open.

## The score

At the end the lights come on and the Professor counts the ghosts.

| Ghosts caught | The Professor says | Fireworks |
|---|---|---|
| 0 | "Awwwww, you didn't get ANY?!" | none |
| 1 | "Just one. Pretty poor." | small |
| 2 | "Only two? That's no good." | small |
| 3 | "Three? You could do better." | small |
| 4 | "Not so bad." | small |
| 5 | "You're getting the hang of it, Luigi!" | medium |
| 6 | "Well done, Luigi!" | medium |
| 7 | "That's how to do it, Luigi!" | medium |
| 8 | "Go get those ghouls, Luigi!" | medium |
| 9 | "Excellent, Luigi!" | large |
| 10 | "Positively dazzling, Luigi!" | extra large |
| 11 | "I am plumb astounded, Luigi!" | extra large |
| 12 or more | "Hoo, I can't count that high!" | extra large |

The score changes nothing else. There is no prize. Large and extra large look exactly the same, because of a mistake in the program:
see [Fireworks](Fireworks.md).

There are never more than 11 ghosts, so the line for 12 or more should never come up.

**Tested:** we ran two sessions in an emulator with Luigi standing still. He caught
nothing, no ghost came back, and all five waves still ran to the end. In both
sessions they were 1, 1, 1, 2 and 5 ghosts.

## First visit and later visits

| | First visit | Later visits |
|---|---|---|
| Start | longer lesson; Luigi gets about 7 seconds to try the vacuum | short lesson |
| Waves and scores | the same | the same |
| Afterwards | the Professor offers a trip to the Gallery; "no" returns to the lab | straight back to the lab |

If Luigi's health runs out here, there is no game over. The room starts again and the
Professor says: "Luigi, that was a sorry effort!" Their attacks do no damage, but
Luigi can still faint here: a ghost on the vacuum [drags him along](Dragged-by-a-Ghost.md) and takes 15 HP a second
if you leave the stick alone. In two test runs that was enough on the second ghost. In the USA version one of the two phrases he speaks here [has no sound](Sounds-Nobody-Hears.md#a-silent-professor).

## The other minigame: Jarvis's jars

The mansion has one more game with rules and a score. In the Ceramics Studio, Jarvis
challenges Luigi to freeze him as he pops out of his jars.

- He pops out seven times, faster each time. The wait drops from about 7 seconds before the
  first to 2 before the last.
- You need all seven. If you win, the real fight starts.
- If you lose or say no, Luigi is put out of the room. You can try again.

What happens after that: [Jarvis's jars](Jarviss-Jars.md).

Vincent Van Gore's scene in The Artist's Studio plays the same music, but it has no
score.

## Leftovers

- **Ten more gates.** The room was planned with 15 gates: five in the floor and ten in
  the walls. Nine of the wall gates are still placed. Number 11 is missing and number 14
  is misnamed "gate114".
- **Three spare waves.** Waves of 1, 2 and 3 ghosts that use all 15 gates are set up,
  but no script starts them.
- **"Open every gate" switch.** See [Unused content](Unused-Content.md). Nothing sets it.

**Where this comes from:** `event09` (first visit), `event10` (later visits), `event08`
(lab menu), `event33` (Jarvis) and `event38` (Van Gore); map 3 tables `generatorinfo`
(`step1_1` to `step1_3`, `mg_gene1` to `mg_gene3`) and `characterinfo` (gates); paths
`mg_path0` and `mg_path1`; `mgyapoo1.prm`; `AGeMinigame1_ExecPickSpawnPoints`
(`0x80111FE0`), `AGeMinigame1_ExecSpawnAtPickedPoints` (`0x80112140`), `MainGame_UpdateGoodNight` (`0x8005F814`,
health at zero) and `AITubone_ExecSyutugen2` (`0x8006BEB8`, the freeze count).

**Details:** [event_scripts.md](../docs/event_scripts.md).
