# A voice behind the door

Some scenes in the mansion last only a few seconds, and it is easy to finish the game without ever seeing them. Here are four.

## "Er, um... OCCUPIED!"

The Washroom on the first floor is locked, and [no key fits](Keys-and-Doors.md). Try the door anyway: somebody answers.

| When | What the voice says |
|---|---|
| before the Boos are out | "Er, um... OCCUPIED!" |
| after they have [escaped](The-Storage-Room.md) | the same, and then: "Actually, I'm afraid to leave because of all the Boos out there. Are there still Boos in this area?" |

It is [Toad](Toad-and-Saving.md). The door opens once Luigi has caught five Boos, and there he stands. He has dropped something important into the toilet.

In Japanese he calls 「はいってまーす！」, which is what one really calls from a toilet there: "I'm in here!"

## A look at the Nursery

Luigi finds the key to the Nursery in the Master Bedroom. When he steps out into the hallway with it, the picture leaves him for about 8 seconds: it floats along the
hallway and stops at the Nursery door. Nobody says a word.

- It only happens **once he has picked up that key**.
- It comes **once**.
- It can be missed. At the other end of the same hallway there is a spot that switches the scene off. If Luigi gets there first, he never sees it.

## "Do not try to wake me"

The first time Luigi steps into the Guest Room, the picture drifts through the upside-down room to the bed. [Sue Pea](Sue-Peas-Sleep.md) appears above it as a violet glow and talks in
her sleep: "(... Do not try to wake me...)". Then everything shakes: "(... GOOOO AAWAAAAY!!!)". The scene takes about 19 seconds and costs nothing. It comes once.

Her Japanese line is much more solemn. 「われを　おこすな」 is how old spirits talk in stories: "Thou shalt not wake me."

## Vincent's last words

When all seven groups of paintings are beaten, [Vincent Van Gore](The-Artists-Studio.md) says goodbye to them: "But even if I disappear, my work will live on... Art eez eternal!" Then he
notices that only one of his creations is left, namely himself. "Zut alors!" And his heart shows.

## What was tested

In an emulator, with the USA version. A small program of ours placed Luigi and switched on the marks for the key and the Boos.

- **The Washroom:** he pressed A at the door in two games, one before and one after the Boos' escape. Both answers were read from the screen.
- **The Nursery:** the scene played in one game and lasted 243 frames. It did not come again. In another game Luigi first visited the spot at the other end, and it stayed away.
- **Sue Pea:** 583 frames, both lines. When Luigi left the room and came back, she kept quiet.

Vincent's words come from the test on his own page and from the text file.

**Where this comes from:** the scripts `event47` (Washroom), `event31` and `event51` (Nursery), `event87` (Sue Pea) and `event82` (Vincent). `Door_UpdateAll` (`0x8001BDD8`) turns on mark 175
when Luigi tries the Washroom door, and `Player_HandleMessage` (`0x800AEEA8`) mark 80 when he picks up key 27. Mark 19 switches the Nursery scene off.
The function names are ours.
