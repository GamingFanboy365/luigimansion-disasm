# Melody's quiz

Melody Pianissima plays for Luigi and then asks him about the piece. Only a right answer leads to a fight.
A third question was written too, but the game can never ask it.

## Getting her to appear

Knock on all seven instruments in the Conservatory: three drums, the bass, the xylophone, the harp and the
trumpet. The grand piano is hers and does not count.

- The order does not matter, and there is no hurry. An instrument keeps playing. What they play: [The Conservatory band](The-Conservatory-Band.md).
- **Stay in the room.** Leaving it stops every instrument, and the count starts again from zero.

With the seventh she appears, thanks Luigi for the performance and plays a piece of her own.

## The questions

She picks one of two at random.

| Question | Choices | Right |
|---|---|---|
| What did the composer have in mind? | Water; Sky; Er, I don't know. | the first |
| Which famous game is the song from? | Mario Bros.; Super Mario World; Super Mario Bros. 3 | the third |

- **Right:** she is impressed, and the fight begins.
- **Wrong:** she is insulted and leaves. It is not final. Go out of the room and come back, and the
  instruments can be played again.

The script also remembers that she has thanked Luigi and introduced herself, and leaves that out when she asks again.

## The fight

She sends out six sheets of music. The vacuum alone is enough for them, they need no light. Once the last one is
gone, she looks around in surprise and her heart shows. See
[when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md#ghosts-with-helpers).
If you miss the moment, she plays on and the sheets return one by one. More about the fight: [Melody's sheet music](Melodys-Sheet-Music.md).

## The question nobody hears

The script has a third part, complete with its own piece of music. She says that she wrote this song herself and asks
for its name:

- Tataketo's theme
- Tokeketa's theme
- **Totakeke's theme** (right)

The line that picks a question lists only the first two, so this one never comes up. The
two versions of the game stopped at different points:

| | Japan | USA |
|---|---|---|
| Can the third question be asked? | no | no |
| Its text | only the word `dummy`, for the question and each answer | finished and translated |

## Differences in the Japanese version

- The first question has "underwater" and "**underground**", where the USA version has "Water" and "Sky".
- The games are simply called マリオブラザーズ, マリオワールド and マリオ３.
- She is called ピアン (Pian), and after a wrong answer she tells Luigi to go outside and cool his head.

**Where this comes from:** `Event/event03.szp` in both versions: the script `event03.txt` (`RAMDOMJMP`,
`CHOICE`, `COUNTJMP`) and its messages; `Furniture_CheckInstrumentPuzzles` (`0x800321FC`);
`EnPianist_CountActiveType8B` (`0x800CC2FC`) and `EnPianist_ExecKyoro` (`0x800CBF4C`).

**What was tested** (USA version, in an emulator, with real knocks, buttons and vacuum; a small program of ours
put Luigi next to the instruments):

- The seventh instrument set off her scene all eight times. Whenever Luigi got out of the room before that, the count
  was back at zero.
- Both questions came up. The right answer to the second one started the fight. Two wrong answers to the first one
  ("Sky" and "I don't know") made her leave. We did not try "Water"; that it is right is read from the script.
- After a wrong answer we left the room and came back: the instruments were silent, and playing all seven worked again.
- Three rounds of six sheets were caught, and the heart showed after each.
