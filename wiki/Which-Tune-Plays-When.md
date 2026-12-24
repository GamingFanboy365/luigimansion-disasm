# Which tune plays when

The game has 81 different pieces of note music, and each has a file name. Most names end in `.com`, which is [only a file ending](Music-and-Sound.md#what-the-file-names-tell).
Long names are cut off on the disc; we wrote out the endings that are clear. Many names mix Japanese and English, so there is a column for that.

## Walking around

| Tune | When | About the name |
|---|---|---|
| `Tittle.com` | title screen | "title", with one T too many |
| `select.com` | choosing a saved game | |
| `LuigiSings.com` | nearly everywhere in the mansion | [he hums it](The-Music-Follows-Luigi.md) |
| `Room_Baby.com` | near the baby | |
| `DanceHall.com` | in the room with the dancing couple | |
| `Telesa.com` | in a room where a Boo is about | *teresa* is a Boo |
| `Kinopio.com`, `Kinopio_Light.com` | with [Toad](Toad-and-Saving.md) | *Kinopio* is Toad |
| `Mario02.com` | played by the [Conservatory's instruments](The-Conservatory-Band.md) | |
| `HeyHoo.com` | in one area of the mansion, USA version only | |
| `OyamaLab.com` | in [the Lab](The-Lab.md) | *Oyama* is the Professor |
| `Gallery.com` | in the [Gallery](Gallery.md) | |

## Short tunes for one moment

| Tune | When |
|---|---|
| `Light.com` | a room [lights up](Lighting-Rooms.md) |
| `GetKey.com`, `GetKey_Heart.com` | Luigi picks up a key or another important item |
| `DoorLoop.com` | a door sends Luigi back to where he was |
| `Warp.com` | Luigi [travels through a mirror](Mirrors.md) |
| `GoodNight.com` | Luigi has [no HP left](Luigis-Health.md#good-night) |
| `BattleClear.com` | at the end of one of Luigi's movements; the name says a fight is won |

## Ghosts

| Tune | When | About the name |
|---|---|---|
| `Fishing_Zako.com`, `Fishing_Event.com` | a ghost hangs on the vacuum | catching ghosts is "fishing" here; *zako* is small fry |
| `Babyroom.com` | the baby wants to play | |
| `PianistQuiz01` to `03`, `PianistBattle.com` | [Melody's quiz](Melodys-Quiz.md) and what follows | |
| `Event_Speak.com` | Madame Clairvoya, Vincent van Gore, the twins, Jarvis and others talk | |
| `Event_Game.com` | [hide and seek](Hide-and-Seek.md), [Jarvis's game](Jarviss-Jars.md) and Vincent van Gore's fight | |
| `PictureSays.com` | [the talking pictures](The-Talking-Pictures.md) | |
| `TelesaSpeak.com`, `TelesaSpeak2.com` | a Boo speaks at the balcony and in front of the Secret Altar | |

## Bosses

| Boss | Before | The fight |
|---|---|---|
| [Chauncey](Chauncey.md) | `BabyDemo.com` | `BabyBattle.com` |
| [Bogmire](Bogmire.md) | `BlueOhaka.com`, `BlueDemo.com` | `BlueBattle.com` |
| [Boolossus](Boolossus.md) | `TelesaDemo01.com` | `TelesaBattle.com` |
| [Bowser](The-Last-Fight.md) | `KuppaDemo01.com`, `KuppaDemo02.com` | `KuppaBattle.com`, then `KuppaDemo03.com` |

*Ohaka* is a grave, and *Kuppa* is Bowser. After a boss, `Room_AfterBoss.com` plays, and `Total_Picture.com` on [the results screen](The-Results-Screen.md).

## Scenes

| Tune | When | About the name |
|---|---|---|
| `Demo_Entrance.com` | the first look round the Foyer | a "demo" is a cutscene |
| `Demo_FirstDoc.com`, `Demo_FirstMon.com` | the first scene with the Professor; the one where a ghost vanishes and leaves a key | |
| `Demo_BabyCrie.com` | a short scene upstairs, before the baby | |
| `Demo_Sakasa.com` | [Sue Pea](Sue-Peas-Sleep.md) turns her room round | *sakasa* is "upside down" |
| `Demo_Lion1_1.com`, `Demo_Lion2.com` | at the bottom of the well, where Luigi looks through the lion's mouth | |
| `Change_Kabe.com` | the wall in the Storage Room moves | *kabe* is a wall |
| `Change_Water.com` | the scene in the Pipe Room | |
| `Change_Mayoi.com` | the candles in the [Astral Hall](Candles.md) | *mayoi* is getting lost |
| `Telescope.com`, `Demo_Star.com` | in the Observatory; the second one only in the USA version | |
| `Demo_TeleOpen.com`, `Demo_TeleCheck.com` | the Boos get out; a Boo looks whether Luigi has caught enough of them | *Tele* is short for *teresa* |
| `OyamaCall.com`, `OyamaSpeak.com` | the Professor calls and talks | |
| `OyamaPress.com` | ghosts are pressed into pictures | |
| `Demo_GetPicture.com` | Luigi has Mario's painting | |
| `Ending01.com` to `Ending03.com`, `Ochi01` to `03`, `StuffRoll.com` | [the ending](The-Ending.md) | *ochi* is the punch line; "stuff roll" should be "staff roll" |

The [Training Room](Training-Room.md) has four tunes of its own, one each for the lesson, the practice, the stop and the result.

## Six tunes nobody hears

| Tune | What is in it |
|---|---|
| `Mario.com` | 85 seconds that begin like the theme of Super Mario Bros. Its instruments are [only on the Japanese disc](Sounds-Nobody-Hears.md#a-mario-tune) |
| `Room_Space.com` | 7 notes |
| `Total_Score.com` | 6 notes |
| `TelesaDemo02.com` | 14 notes in two seconds |
| `Demo_Lion1_2.com` | 18 notes in three seconds |
| `Total.com` | nothing at all |

`TelesaDemo02.com` and `Demo_Lion1_2.com` were nearly used. Scripts start music by a number, and both have one. But none of the 99 scripts asks for it, in Japan or in the USA.
Their neighbours `TelesaDemo01`, `Demo_Lion1_1` and `Demo_Lion2` are used, so these two were probably meant for the same scenes.

## What was tested

This page is mostly read from the code and the scripts: we looked up every place that starts music. In an emulator we asked for the two unused tunes by hand, on the map of the mansion.
Both started, and stopped by themselves after about two and three seconds. We checked that they were running but did not judge them by ear.

**Where this comes from:** the list of sequences in `AudioRes/JaiInit.aaf`; `Sound_BgmIdTable`, the numbers for scripts; the command `BGM` in `Event/*.szp`; and the callers of
`Sound_RequestBgm`, `Sound_StartMainBgm` and `Sound_StartBgmTrack`. The function names are ours. Every sequence is listed in [format_audio_seq.md](../docs/format_audio_seq.md).
