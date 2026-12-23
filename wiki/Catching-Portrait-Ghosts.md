# When a portrait ghost shows its heart

A [portrait ghost](Portrait-Ghosts.md) can only be stunned while its heart shows. The game
calls this moment `SINPAKU` (心拍, "heartbeat"). Each ghost has its own trigger, and for many
of them the heart shows only for a short time.

Once it shows, shine the [flashlight](Flashlight.md) on the ghost and start the vacuum.

For a hint, [read the ghost's thoughts](Reading-a-Ghosts-Heart.md) with the Game Boy Horror.

The four [bosses](Boss-Fights.md) work differently and are not on this page.

## The family

| Ghost | What makes the heart show | For how long |
|---|---|---|
| [Neville](Neville-and-Lydia.md) | Turn your back. He appears, reads for two rounds, then yawns. Facing him before that hides him again | one yawn |
| [Lydia](Neville-and-Lydia.md) | Open the [curtain](Things-That-Wake-a-Ghost.md#curtains) with the vacuum. The draught bothers her | 1.3 seconds, then she goes to close it |
| Henry and Orville | Win their [hide-and-seek](Hide-and-Seek.md), then suck their toy away. They fall and bounce | 2 seconds |
| [Nana](Nanas-Knitting.md) | Knock on her table, then hit her with the [3 balls of yarn](Things-That-Wake-a-Ghost.md#nanas-yarn) | just under 2 seconds. If she gets away, it is back soon after she reappears, without more yarn |

## Ghosts who must be disturbed

| Ghost | What makes the heart show | For how long |
|---|---|---|
| Mr. Luggs | Eat up his [dinner](Dinner-with-Mr-Luggs.md) with the vacuum. He attacks with rounds of 1, 2, 3, 4 and 5 fireballs, each round faster, then collapses. If a fireball hits you, he starts that round again | 4 seconds, or longer while the light holds him |
| Spooky | He goes for the bone and eats. The bone comes from a small skeleton, which his attacks call in. See [Spooky and the bone](Spooky-and-the-Bone.md) | while he eats, as long as the bone is near him |
| [Biff Atlas](Biff-Atlas-Workout.md) | Hit him 3 times with his own [swinging equipment](Things-That-Wake-a-Ghost.md#biff-atlas-and-his-equipment). Knock on it from the side away from him | 4 seconds, then he gets up. From then on, one hit is enough |
| [Miss Petunia](Miss-Petunias-Bath.md) | Open the curtain with the vacuum, then hit her with ice | 3 seconds |
| Slim Bankshot | Catch his [billiard balls](Slim-Bankshots-Billiards.md) with the vacuum and throw them back. 3 hits are needed | 4 seconds. From then on, one hit is enough |
| [Sue Pea](Sue-Peas-Sleep.md) | Wet her 3 times with water. A hit only counts once she is asleep again | 5.6 seconds, then she sleeps again. From then on one splash is enough |
| [Shivers](Shivers-Long-Walk.md) | Touch any of the 3 candles he carries with fire. One touch lights all three. Then he runs to the Butler's Room, and the heart shows there, about 45 seconds later | about 3.6 seconds; longer with the light on him |
| [Sir Weston](Sir-Westons-Ice.md) | Mind the [icicles](Icicles.md). Light both fires and let him finish his [speech](What-Starts-a-Scene.md#a-chain-you-can-watch). Then keep fire on his ice: it takes 100 hits, but fire hits on every frame, so a little over 3 seconds of flame are enough | 2 seconds, or longer while the light holds him. Then the ice is back in full, or only a tenth of it if he got away. Leaving the room puts the fires out |

After Mr. Luggs has collapsed once, he no longer builds up: every later round has 5 fireballs at
top speed, and he collapses again after one round.

## Ghosts who show it by themselves

| Ghost | When | For how long |
|---|---|---|
| [The Floating Whirlindas](The-Floating-Whirlindas.md) | **Stand on the turning floor.** First catch the six [Dancing Ghost Guys](Ordinary-Ghosts.md#light-first-then-the-vacuum); the couple only comes then. They pause after at most two other dance figures | 6.7 seconds |
| [Uncle Grimmly](Uncle-Grimmlys-Scare.md) | He tries to scare you: a chance of 1 in 4 each time one of his movements ends, and only while you are not facing him | 1 second |

## Ghosts with helpers

| Ghost | When | For how long |
|---|---|---|
| [Melody Pianissima](Melodys-Sheet-Music.md) | First answer [her question](Melodys-Quiz.md). Then: none of her six sheets of music is left | until the first sheet comes back, 6.7 seconds after you caught it |
| Vincent Van Gore | All seven groups of [painted ghosts](The-Artists-Studio.md) are beaten, and he has made his speech | about 20 seconds, again and again |
| [Clockwork Soldiers](The-Clockwork-Soldiers.md) | First start all [3 wind-up toys](Things-That-Wake-a-Ghost.md#instruments-and-toys) to wake them. Then: the vacuum has pulled the key off the soldier's back, while the key turns; behind him is a good place, but the front works too | while it wobbles |
| Madame Clairvoya | She has read all of [Mario's lost things](Marios-Lost-Things.md) and laughs | about 11 seconds, again and again |

## Jarvis

[Jarvis](Jarviss-Jars.md) first wants to play. He looks out of his jars 7 times, for 2 seconds each time,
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
| Lydia | real vacuum on the curtain | open after 50 frames of vacuum; heart for 44 frames (40 in the code). She closed it, we opened it again, and it worked again. Caught with light and vacuum in an earlier test |
| Nana | real: table knocked, yarn caught and thrown | three fights, 3 hits out of 3 throws in each; heart straight after the third hit, for 52 to 54 frames. Later caught twice with light and vacuum |
| Slim Bankshot | real: his balls caught and thrown back | heart after the third hit. In an earlier test with a short cut it lasted 121 frames (120 in the code) |
| Biff Atlas | real knocks on his equipment | heart after the third hit, for 238 frames; after he got up, one more hit brought it back for 123 frames (120 in the code). Caught in [two complete fights](Biff-Atlas-Workout.md#two-complete-fights) |
| Sue Pea | real water | exactly 3 hits, then the heart |
| Miss Petunia | real vacuum on the curtain, real ice | open after 80 frames of vacuum; one touch of ice each time; heart 3 times, for 130 to 210 frames |
| Mr. Luggs | real vacuum on the food, and Luigi dodging on foot | all five rounds, then collapsed; heart 4 times, for 122 frames each (120 in the code) |
| Spooky | real, from waking him to catching the skeleton with light and vacuum | the skeleton dropped the bone; heart twice, for 123 and 258 frames |
| The Floating Whirlindas | real: masks, light and vacuum on all six dancing ghosts | the couple came after the sixth; heart for 202 frames. [Caught](The-Floating-Whirlindas.md#catching-them) in another test, with two hearts. In an earlier test with a short cut, 4 times for 203 frames each (200 in the code) |
| Clockwork Soldier | real knocks on the 3 toys, real vacuum on the key | the key came off and the heart appeared, for 236 frames |
| Sir Weston | real fire, with a tank that never ran empty | both fires lit, and his ice gone 3 times in each of two fights, after 7 to 10 seconds with some misses; heart for 61 or 62 frames (60 in the code), or 199 while the light held him |
| Shivers | real fire, sprayed at a candle | all three candles lit at once; heart for 109 frames. Later caught in three runs out of three with light and vacuum |
| Uncle Grimmly | real, in the blackout, with Luigi facing away | heart 7 times, for 30 frames each. Later caught twice with light and vacuum |
| Melody Pianissima | real: all 7 instruments, her question, and the vacuum on her sheets | heart 3 times, for 188 to 215 frames |
| Madame Clairvoya | real light on the crystal ball and all five readings; short cut: the five things were given to Luigi | heart for 302 and 850 frames, then for 130 when the test ended |
| Henry and Orville | their real game and fight: boxes opened with A, toys pulled off with the vacuum, both caught | each heart mostly 63 to 66 frames (60 in the code); now and then only about 33 |
| Vincent Van Gore | real: all seven groups of [painted ghosts](The-Artists-Studio.md) caught, then Vincent himself with light and vacuum | caught in three pulls. In an earlier test we left him alone, and the heart came 4 times in a row, for 555 to 667 frames |
| Jarvis | his real event and real ice, with Luigi put in front of each jar | two tries: once all 7 looks were hit and the fight began, once not; heart many times, mostly for 25 to 52 frames. Later caught twice with light and vacuum |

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
- Curtains, yarn and equipment: see [things that wake a ghost](Things-That-Wake-a-Ghost.md)
- Jarvis: the event script `event33`, and `KtEnTubone_OnExecSt104` (`0x8009D938`)
