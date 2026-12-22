# When a portrait ghost shows its heart

A [portrait ghost](Portrait-Ghosts.md) can only be stunned while its heart shows. The game
calls this moment `SINPAKU` (心拍, "heartbeat"). Each ghost has its own trigger, and for many
of them the heart shows only for a short time.

Once it shows, shine the [flashlight](Flashlight.md) on the ghost and start the vacuum.

The four [bosses](Boss-Fights.md) work differently and are not on this page.

## The family

| Ghost | What makes the heart show | For how long |
|---|---|---|
| Neville | Turn your back. He appears, reads for two rounds, then yawns. Facing him before that hides him again | one yawn |
| Lydia | Open the curtain. The draught bothers her | 1.3 seconds, then she goes to close it |
| Henry and Orville | Win their [hide-and-seek](Hide-and-Seek.md), then suck their toy away. They fall and bounce | 2 seconds |
| Nana | Hit her with 3 balls of yarn | until she is stunned. If she gets away, it is back soon after she reappears, without more yarn |

## Ghosts who must be disturbed

| Ghost | What makes the heart show | For how long |
|---|---|---|
| Mr. Luggs | Eat up his [dinner](Dinner-with-Mr-Luggs.md) with the vacuum. He attacks with rounds of 1, 2, 3, 4 and 5 fireballs, each round faster, then collapses. If a fireball hits you, he starts that round again | 4 seconds, or longer while the light holds him |
| Spooky | He goes for the bone and eats. The bone comes from a small skeleton, which drops it when it is caught or disappears | while he eats, as long as the bone is near him |
| Biff Atlas | Hit him 3 times with his own swinging equipment, from close by | 4 seconds, then he gets up. From then on, one hit is enough |
| Miss Petunia | Open the curtain, then hit her with ice | 3 seconds |
| Slim Bankshot | Hit him 3 times with his own billiard balls | 4 seconds. From then on, one hit is enough |
| Sue Pea | Wet her 3 times with water. A hit only counts once she is asleep again | until she is stunned, and it comes back by itself if she gets away |
| Shivers | Touch any of the 3 candles he carries with fire. One touch lights all three | about 3.6 seconds, in the middle of his fright |
| Sir Weston | Light both fires and let him finish his [speech](What-Starts-a-Scene.md#a-chain-you-can-watch). Then keep fire on his ice: it takes 100 hits, but fire hits on every frame, so a little over 3 seconds of flame are enough | 2 seconds, or longer while the light holds him. Then the ice is back in full. Leaving the room puts the fires out |

After Mr. Luggs has collapsed once, he no longer builds up: every later round has 5 fireballs at
top speed, and he collapses again after one round.

## Ghosts who show it by themselves

| Ghost | When | For how long |
|---|---|---|
| The Floating Whirlindas | They pause after at most two other dance figures | 6.7 seconds |
| Uncle Grimmly | He tries to scare you: a chance of 1 in 4 each time one of his movements ends, and only while you are not facing him | 1 second |

## Ghosts with helpers

| Ghost | When | For how long |
|---|---|---|
| Melody Pianissima | None of her sheets of music is left | about 6.5 seconds, until she sends new ones |
| Vincent Van Gore | All seven groups of [painted ghosts](Lighting-Rooms.md#rooms-with-a-portrait-ghost) are beaten, and he has made his speech | about 20 seconds, again and again |
| Clockwork Soldiers | The key is off the soldier's back and it is not attacking | while it wobbles |
| Madame Clairvoya | She has read all of [Mario's lost things](Marios-Lost-Things.md) and laughs | about 11 seconds, again and again |

## Jarvis

Jarvis first wants to play. He looks out of his jars 7 times, for 2 seconds each time,
and you must hit him with ice every time.

| Look | Pause before it |
|---|---|
| 1 | 6.7 seconds |
| 2 | 5.3 seconds |
| 3 | 4.7 seconds |
| 4 | 4 seconds |
| 5 | 3.3 seconds |
| 6 | 2.7 seconds |
| 7 | 2 seconds |

Miss a single one and he throws you out of the room. Hit all 7 and the fight begins. Now he pops in
and out of the jars, and his heart shows for a little over a second each time he is out.

## What was tested

We tried most of these in an emulator, with the USA version. A small program of ours put Luigi in
the room. "Real" means that it used the light, fire, water, ice or vacuum as a player would.
"Short cut" means that it set off the trigger directly in memory. The game runs at 30 frames
per second.

| Ghost | Trigger | What happened |
|---|---|---|
| Neville | real | yawned with Luigi's back turned; stunned during the yawn |
| Lydia | short cut: curtain open | heart for 44 frames (40 in the code); then caught with light and vacuum |
| Nana | short cut: 3 yarn hits | heart straight after the third hit, and it stayed |
| Slim Bankshot | short cut: 3 ball hits | heart for 121 frames (120 in the code) |
| Biff Atlas | short cut: 3 equipment hits | heart for 122 frames (120 in the code), then again after each single hit |
| Sue Pea | real water | exactly 3 hits, then the heart |
| Miss Petunia | short cut: curtain open; real ice | the ice brings the heart. We could not time it cleanly |
| Mr. Luggs | real vacuum on the food, and Luigi dodging on foot | all five rounds, then collapsed; heart 4 times, for 122 frames each (120 in the code) |
| Spooky | short cut: bone placed | heart while he ate; then caught with light and vacuum |
| The Floating Whirlindas | short cut: the dancing ghosts removed | heart 4 times, for 203 frames each (200 in the code) |
| Clockwork Soldier | short cut: key taken off | the heart appeared while it wobbled |
| Sir Weston | real fire, with a tank that never ran empty | both fires lit, and his ice gone 3 times in each of two fights, after 7 to 10 seconds with some misses; heart for 61 or 62 frames (60 in the code), or 199 while the light held him |
| Shivers | real fire, sprayed at a candle | all three candles lit at once; heart for 109 frames |
| Uncle Grimmly | real, in the blackout, with Luigi facing away | heart 7 times, for 30 frames each |
| Melody Pianissima | short cut: fight started and her sheets removed | heart 13 times, for 196 or 197 frames |
| Madame Clairvoya | short cut: fight started | heart 6 times, for 327 to 381 frames |
| Henry and Orville | their real event and boxes; short cut: boxes opened and toys taken directly | each heart mostly 63 to 66 frames (60 in the code); now and then only about 33 |
| Vincent Van Gore | his real events; short cut: painted ghosts removed | all seven groups came, then his speech, then the heart 4 times in a row, for 555 to 667 frames |
| Jarvis | his real event; short cut: ice hits | 7 looks, then the fight; heart 4 times, for 36 to 41 frames |

**Where this comes from:** `EnThought_StartSinpaku` (`0x800BF488`) and the places that call it.

- Family: `EnThought_IsPlayerFacingAway` (`0x800F548C`), `AEnFamily_MotherSinpakuFrames`
  (`0x804D4814`), `StaticInit_AEnTwinsParams` (`0x8010C03C`)
- Hits and times: `AEnBuilder_HitsToDown` (`0x804D4C61`), `AEnBuilder_SinpakuFrames`
  (`0x804D4C6C`), `AEnHustler_HitsToDown` (`0x804D472C`), `AEnHustler_ChanceFrames`
  (`0x804D472A`), `SaEnEater_ShotsPerAttack` (`0x804D6235`), `SaEnEater_TaoreFrames`
  (`0x804D6236`), `SaEnDancer_ChankamaFrames` (`0x804D5F25`), `AILamp_LitCount` (`0x804D8768`)
- Second tries: `SaEnEater_UpdateShot` (`0x8014B208`), `SaEnFood_UpdateSuckedPortions` (`0x8014BFB0`),
  `AEnESkull_SpawnBone` (`0x8010A368`), `AILamp_ResetOnRoomHidden` (`0x80071FE8`)
- Shivers and Uncle Grimmly: `SaEnSituji_TryLightCandles` (`0x80146D64`),
  `SaEnSituji_ExecHetaru` (`0x801466F8`)
- Jarvis: the event script `event33`, and `KtEnTubone_OnExecSt104` (`0x8009D938`)
