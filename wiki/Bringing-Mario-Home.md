# Bringing Mario home

Everything between the last fight and the staff roll: the call, the painting, the lab, and the machine that turns Mario back.
There is nothing left to fight, and Luigi cannot walk around until it is over.

## In short

| Step | Where | What starts it |
|---|---|---|
| 1. The Professor calls | Secret Altar | Luigi picks up King Boo's crown |
| 2. Luigi takes the painting down | Secret Altar | the end of the call |
| 3. The last ghosts become paintings | the lab | the trip there |
| 4. [The count](The-Results-Screen.md) and the save screen | the lab | the end of the Professor's scene |
| 5. Mario comes back | the machine's room | the save screen closes |
| 6. [The staff roll and the ending](The-Ending.md) | | the end of Mario's scene |

## The call and the painting

The Professor praises Luigi and gets so moved that he has to pull himself together: "(Get ahold of yourself, Gadd!)". Luigi has told him
that King Boo jumped into a painting of Bowser. In sixty years of research, he has never heard such a thing.

Then the game walks Luigi up to the painting. Mario has fallen asleep in it. The Professor thinks he "collapsed with relief and
exhaustion" when he saw his brother.

Three things are swapped the moment Luigi has the crown:

- the frame, the back of the painting and one lamp of the room are taken away;
- a painting that can be carried hangs in their place, with Mario in it;
- a second character called `mphand` stands ready, hidden. It shows up 3.6 seconds after Luigi reaches out, for 2.7 seconds.

## In the lab

The Professor has words for this visit alone. The mansion the Boos built "disappeared into the night", but the treasure is real, and Luigi
may keep it all. Then he wants to get Mario back, but not yet: "first we have to take care of these last ghosts!"

After the ghosts come the count and the save screen. The save screen decides where the story goes. After the first three bosses it sends Luigi back to the
lab. Once King Boo is caught, it goes straight on to Mario.

## Mario comes back

The scene lasts 70 seconds and has no words at all. It plays in a copy of the machine's room that is used for nothing else.

| After | What you see |
|---|---|
| 0 seconds | the painting hangs on an arm above the machine and is let down into it |
| 7 seconds | a stamp comes down on it |
| 11 seconds | what is left, a flat Mario, spins in a drum with a round window, like in a washing machine |
| 17 seconds | water. Mario turns round and round and slowly gets his shape back |
| 27 seconds | the drum is empty, and a lump runs through the pipe |
| 33 seconds | a smoking vent. Luigi comes closer and puts his face right up to it |
| 38 seconds | **the front of the vent flies off, and Luigi ends up on the floor** |
| 44 seconds | Mario lands on his head, then sits up, dizzy. **The front of the vent is stuck around his neck** |
| 51 seconds | Luigi looks at him, and a tear runs down his cheek |
| 58 seconds | Mario looks up |
| 60 seconds | Luigi points at him, throws his head back and laughs |
| 65 seconds | Mario again, while the picture closes in a circle around his face |

Mario's vent and Luigi's tears are characters of their own. The script calls them `dm_waku`, "frame", and `dm_namida`, "tears"
(see [words for things](learn-japanese/Things-and-Code.md)).

## What was tested

In an emulator, with the USA version. Our program marked the four bosses as beaten and the crown as picked up, while Luigi stood in the
Foyer. From there, the game did everything alone; we only pressed A for the texts.

- The call came, Luigi was brought to the painting and then to the lab. After the texts, the count and the save screen, Mario's scene started. The staff roll followed.
- With King Boo not marked as beaten, the save screen led back to the lab, and Mario's scene did not come.
- We started Mario's scene once more on its own and took a picture every 2 seconds. The times in the table come from the script and these pictures.

The swap at the painting, and the times for `mphand`, are read from the room's lists and the script.

**Where this comes from:** `event88` (the call and the painting), `event02` (the lab), `event52` (Mario's scene, in `map12`), `Player_UpdateItemGet`
for the crown, `MainGame_UpdateAccount` (`0x8000F140`), `SaveScreen_Init` (`0x800533E8`), `Player_GetProgressStage` (`0x80061974`), and the
furniture and character lists of room 70 in `Map/map2.szp`. The function names are ours.
