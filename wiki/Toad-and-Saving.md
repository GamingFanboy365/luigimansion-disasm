# Toad and saving

Where the game can be saved, what the four Toads do, and what is still there after
loading.

## Where to save

| Where | When |
|---|---|
| One of the four Toads | see below; not during the blackout |
| The Professor's call after a Boo is caught | during the call |
| The lab | after the money is counted |

There are three save files. How they are kept safe is on [the memory card](The-Memory-Card.md). A used file always starts in the lab, wherever Luigi stood
when he saved.

## The four Toads

Stand near a Toad, face him and press A. It does not work while Luigi is using the
vacuum.

| Toad | Where | First talk | Can save |
|---|---|---|---|
| 1 | Foyer | He asks for help finding Mario. Agreeing cheers him up. | from the first talk, if Luigi agrees |
| 2 | corridor 37 | He is glad to be found. No question. | from the second talk |
| 3 | Washroom (1F) | He dropped something in the toilet. Telling him not to worry cheers him up. | from the second talk |
| 4 | Courtyard | He only cries about the well. | once Luigi has seen Mario down the well and agrees to look for his things |

- **Toad 3 answers before you see him.** Try [the locked Washroom door](A-Voice-Behind-the-Door.md).
- **They turn on the light.** The first three light up their room as soon as they are
  cheered up, with everything a [lit room](Areas-and-Blackout.md) brings.
- **They do not heal Luigi.** His HP stays as it was.
- **Toad 1 changes his line** after the Boos escape and again after the blackout.
- **Toad 4 knows the five things** Mario lost and who can use them: Madame Clairvoya.
  He explains it whenever Luigi says he does not know.
- **The blackout.** All four are gone while the power is out. They are back in their
  places after the lever is pulled.
- **Saying no** to Toad 1 leaves him crying. Next time he skips the story and goes
  straight to the question. That "no" is not saved: after loading, he tells
  everything again.

## What a save keeps

| Kept | Lost |
|---|---|
| HP, treasure, keys, caught ghosts and Boos | where Luigi stood |
| rooms seen and lit, treasure found | the charge of fire, water or ice in the vacuum |
| doors unlocked | damage done to a Boo that got away |
| furniture that has given its money | furniture that gave a heart or nothing: it can give something again |
| **burning doors that were put out** | fake doors that were burned: they stand there again |
| the big story steps (script flags 0 to 84) | small steps in between (script flags 85 to 255) |
| the gallery record: grades, high score, number of wins | |

- **Boos start over.** Every Boo that is still free is back at full HP and in the room
  it [starts in](Boos.md). Within one session the damage stays.
- **Why the doors stay out.** Putting out a burning door is stored like picking up an
  item: the game marks that kind of object as "obtained" in Luigi's record.

After King Boo, the save screen starts the file over. What stays then is described
in [Areas and the blackout](Areas-and-Blackout.md).

**Where this comes from:** the scripts `event17`, `event32`, `event63`, `event04` (the
Toads) and `event29` (the call); `observerinfo` and `eventinfo` in `Map/map2.szp`;
`Event_TriggerPlayerInspect` (`0x8002C364`), `SaveSlot_StoreGame` (`0x80067108`),
`SaveSlot_RestoreGame` (`0x80067050`), `EvtScr_StoreSavedFlags` (`0x80066730`),
`TelesaRecord_Init` (`0x800C44A8`) and `khEnElDoorBase_ExecWaitThenNotify`
(`0x80180568`).

**What was tested** (USA version, in an emulator with a memory card; the game was shut
down and started again before loading):

- One save with 37 HP, a key, an unlocked door, lit rooms, one emptied piece of
  furniture, one doused door, a Boo at 7 HP, some element charge and flags from 16 to
  91. All these were set directly. After loading, everything in the left column that
  was tried was there: the doused door was safe and the other one still burned. The
  Boo was back at 40 HP, the charge was 0, and the flags from 85 up were gone. The
  three stored blocks came back without any change.
- All four Toads: talking, saving, the light in the first three rooms, "no" to Toad 1
  (its mark was gone after loading), and that they leave and return with the blackout.

The rest is read from code and data. The saving code, the places of the Toads and what
their scripts do are the same in the Japanese version.
