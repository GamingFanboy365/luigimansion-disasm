# The results screen

After a boss, the Professor turns the ghosts Luigi has caught back into paintings. Then the game counts up: first the ghosts, then
the money.

## When it comes

One script starts it, `event02`, at the end of the Professor's scene in his lab. The staff note beside the command says 精算コール,
"call the settling of accounts". When the count is over, the game asks whether you want to save.

## First page: the ghosts

**"Now you've caught :"**, with the area under it. Luigi's flashlight throws a round spot of light on a wall, and the paintings appear
in it one after the other. Their names appear on the left.

- **Two seconds per painting.** A or B skips the wait and brings the next one at once.
- **The areas have 3, 6, 7 and 7 paintings.** The page only shows areas with a ghost who was not a painting yet.
- **Old paintings hang there too**, but their names are not listed again.
- **The frame** shows how well the ghost was caught. [The Japanese version picks it differently](Release-Versions.md).

A or B then leads to **"You've caught a total of ..."**. That number counts all portrait ghosts so far, not only the new ones.

## Second page: the treasure

**"You've found :"** goes through everything Luigi has collected since the start of the game, in this order:

1. coins
2. bills
3. gold bars
4. sapphires
5. emeralds
6. rubies
7. diamonds
8. the pink diamond (`cdiamond`), worth only 5,000 G; the crown (`crown`) is counted in the same row
9. the gold diamond (`rdiamond`)
10. pearls, all three sizes in one row
11. the total

Each row shows how many there are and what they are worth together. What a single one is worth is on
[treasure and rank](Treasure-and-Rank.md).

- **A row takes two seconds.** The value starts at 100 and grows by 60 % in every frame, so even millions are there within a second.
- **A row of dots** means that Luigi has none of that kind. Dots take only 0.4 seconds.
- **A or B goes on to the next row** without waiting. A row that is still counting keeps counting.
- **The total counts up by itself.** The page closes with A or B, but not before the total has finished counting. If you let all rows
  run without skipping, it takes two presses.

## What was tested

In an emulator, with the USA version. Our program marked some ghosts as caught, gave Luigi money and gave the same command as the script.

- With three old paintings from area 1 and three new ghosts in area 2, the page skipped area 1, showed area 2 and counted 6 ghosts.
- With Mr. Luggs as an old painting, he hung on the wall, but only the Floating Whirlindas and Melody were listed.
- A painting took 61 frames, a row of dots 13. A row with treasure was only seen with skipping; its two seconds are read from the code, and so are the two presses at the
  end.
- 1,234 coins, 321 bills, 45 gold bars and a few gems gave 20,025,000, exactly what the table of values says.
- With only diamonds and pearls in his pockets, Luigi got dots in the first six rows, then white, pink and gold diamonds, and one row
  for the pearls.
- After the total the game went on to the save question.

How the scene in the lab leads up to it and the screens of the Japanese version, were not tried.

**Where this comes from:** `event02`, `EvtAccount_Start` (`0x8000F094`), `AccountTally_Run` (`0x800501EC`), `AccountTally_UpdateGhostPage`
(`0x8004EE58`), `AccountTally_UpdateTreasurePage` (`0x8004F880`), `AccountTally_ItemUnitValues` (`0x80335B78`), `MainGame_UpdateAccount`, and the
pictures in `res_acnt.szp`.
