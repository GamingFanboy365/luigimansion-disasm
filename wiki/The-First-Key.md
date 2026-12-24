# The first key

The first minutes in the mansion: one locked door, one key, and a ghost that shows Luigi both.

## What to do

1. Wait until the camera has finished its tour of the Foyer. It takes about 14 seconds.
2. Go up the stairs and try the double door to the Parlor. It is locked.
3. **Go back down.** The scene with the ghost starts about 2 seconds later. It never starts while Luigi stays upstairs.
4. Walk over the key on the carpet. Luigi takes it without pressing anything.
5. Go up again and open the door.

**Only the Parlor door counts.** The other door upstairs and the big door downstairs can be tried as often as you like, and nothing happens. The game makes a
note the moment Luigi tries the right one.

## The ghost with the key

| After | What happens |
|---|---|
| 0 seconds | an orange mist floats around the clock over the big door, playing with a key |
| 12 seconds | it drops the key on the carpet |
| 13 seconds | six candles go out, one after the other |
| 17 seconds | the mist flies up the stairs and is gone at the Parlor door |
| 23 seconds | the camera shows the key |
| 26 seconds | Luigi can move again |

So the scene also points the way: the ghost vanishes at the very door that the key opens.

Wherever Luigi was in the Foyer, he stands at the same spot near the carpet afterwards. The scene has moved him there so that he looks at the key.

**There are two keys.** One belongs to the scene and hangs on the ghost. The other lies on the carpet from the beginning, but it can't be seen until
the scene is over. That is the one Luigi picks up.

## Behind the door

As soon as Luigi is in the [Parlor](The-Talking-Pictures.md), the next scene begins. The Professor is fighting an orange ghost with his vacuum, and loses. He introduces
himself, three more ghosts appear, and both run for it. The scene lasts a little over a minute and ends in [the Lab](The-Lab.md). Until then
Luigi has no vacuum at all, only his flashlight.

## What was tested

In an emulator, with the USA version, from the start of the mansion.

- **Doors:** the Parlor door made the note on the first try. Three tries each at the other upstairs door and the big door below did not.
- **The scene:** it started in two games with Luigi in two places downstairs, and lasted 770 frames (26 seconds) both times. In two other games he stayed
  upstairs for 50 seconds, and it did not come.
- **The key:** in two games Luigi walked over it and had the key to door 34. Our quick way into the mansion had given him that key already, so we took it away first.
  With the key in his pocket, the game does not put a second one on the carpet.
- **The Parlor:** we marked the ghost scene as seen and put Luigi behind the door. From there we followed the scene to the Lab once.

The lists and the scripts for all three scenes are the same in the Japanese version.

**Where this comes from:** the scripts `event48` (tour), `event07` (ghost) and `event01` (Parlor), the lists of map 2 (`eventinfo`, `keyinfo`,
`characterinfo`), `Door_UpdateAll` (`0x8001BDD8`), which watches door 34, and `ItemInfo_IsFlaggedInPlayerData` (`0x800E9358`), which keeps a key from appearing twice.
The story marks are 3 (door tried) and 4 (ghost seen). The function names are ours.
