# How the boss fights begin

Every boss gets two scenes: one in the mansion, which takes Luigi away, and one in the arena, before the fight. Together they last up to a minute and a half. This page tells what starts
them and how long you have to wait.

## In the mansion

| Boss | What starts it | Length |
|---|---|---|
| [Chauncey](Chauncey.md) | [rock the wooden horse](Things-That-Wake-a-Ghost.md) in the Nursery, then hit him with a ball | 7 seconds and 11 seconds |
| [Bogmire](Bogmire.md) | catch the three [Mr. Bones](Mr-Bones.md) in the Graveyard, then walk up to the big tombstone | 4 seconds and 12 seconds |
| [Boolossus](Boolossus.md) | walk across the [Balcony](The-Boo-Gates.md) | 23 seconds |
| [Bowser](The-Last-Fight.md) | walk toward King Boo in the Secret Altar | 50 seconds |

The times are for somebody who presses A as soon as a page of text is there. If you read along, it takes longer.

**Chauncey** first asks: "Hey! Wanna play with me?" After the hit it is: "Ow! You gave me an owie! I just wanted to play with you... I HATE grown-ups!" Then he
makes Luigi small: "Small! Itsy! Tiny! Little! Wee!"

**Bogmire** says nothing. Thunder strikes the tombstone four times, he appears there, and the picture fades.

**The Boos** on the Balcony make fun of Luigi: "That scaredy-cat Luigi has made it this far... Oh, we're so frightened!" Then they decide to assume their real form.

**King Boo** talks the most, 13 pages. He admires his painting of Mario and wants one of Luigi to go with it. The only thing he fears is the vacuum. The last words are:
"Now join your brother... inside the painting!"

## In the arena

| Boss | Until Luigi can move |
|---|---|
| Chauncey | 35 seconds |
| Bowser | 33 seconds |
| Bogmire | 24 seconds |
| Boolossus | 19 seconds |

**None of these can be skipped.** We pressed A, B and START all the time, and it was not even a second faster.

- **Chauncey's scene is full of horses.** Twelve wooden horses, made only for this scene, stand there and are gone when the fight starts.
- **Bogmire's scene is a tight piece of work.** He runs on his own clock during it, not on the scene's. So the script is full of notes to the makers themselves, with frame counts all over it and warnings
  that some parts must not be adjusted.
- **Luigi doesn't always stand where he came in.** After Chauncey's scene he is 350 units to the side of the middle and 600 toward the back.

## What was tested

In an emulator, with the USA version. A small program of ours put Luigi in the right place and switched on the marks the scenes wait for. So the horse, the throw and the three
Mr. Bones were not played here.

- **The mansion scenes** played to the end and led to the right arena: Boolossus in two games, the others in one. King Boo's took 1,499 frames, at 30 a second.
- **The arena scenes** ran twice each, once left alone and once with the buttons pressed: 1,044 and 1,057 frames for Chauncey, 998 and 1,007 for Bowser, 718 and 720 for Bogmire, 560 and 561 for
  Boolossus. These are counted from the start of the arena, so a moment of black picture is included. After that Luigi walked, and he still had 100 HP.

**Where this comes from:** the scripts `event22` and `event50` (Chauncey), `event65` (Bogmire), `event71` (the Boos) and `event74` (King Boo) in the mansion, and `event64`, `event66`,
`event72` and `event75` in the arenas; the event tables of maps 2, 9, 10, 11 and 13. `Furniture_UpdateSwingByVacuum` (`0x800331B4`) turns on mark 169 for the horse and
`AEnFamily_EnterHaihai` (`0x80104BD4`) mark 47 after the hit (`AEnFamily_ExecDamage2` leads there). The horses are `dm_moku1` to `dm_moku12`: *mokuba* is Japanese for "wooden horse". The function names are ours.
