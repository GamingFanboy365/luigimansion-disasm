# How characters talk

Nobody in the game reads his lines aloud. The Professor and the Toads have a voice of their own, and the scenes start it by number, next to
the text.

## The Professor

He has two sets of phrases, and each phrase is put together from short pieces.

| | Phrases | Pieces in each | Used in scenes |
|---|---|---|---|
| **New set** | 120 | 1 to 5 | 100 |
| **Old set** | 58 | 3 to 13 | 10 |

- **The new set** is what you hear in the lab, in the Training Room and when he calls. The same phrase comes back with different lines, so the
  sound does not follow the words.
- **The old set** is hardly used. Eight of its phrases belong only to a [leftover script for the lab](Unused-Content.md) that no map
  starts. The other two slipped into the finished game, both in the Training Room: when the Professor scolds Luigi for running out of health there, and in
  the advice about pulling when only two ghosts were caught on a later visit. **In the USA version both are silent**: the program asks for the
  phrases, but their recordings were taken off the disc. In Japan you can hear the second one in full, and the first for an instant. See [Sounds nobody hears](Sounds-Nobody-Hears.md).
- **Five recordings** are only for the opening, where he chases the first ghost.

That the second set is older is our reading: the leftover script uses only that one.

## Ghosts

Ghosts talk in silence, with their usual noises around it. In the USA version five of them make [a sound when they begin](Same-Scene-Two-Versions.md#five-ghosts-found-their-voice), Melody Pianissima a laugh.

## The Toads

The Toads share five recordings. All five are used in the scene with the first Toad, four with the one in the Courtyard, and two with each
of the others.

## Luigi

He never has lines, but plenty of sounds. See [his call](Luigis-Voice.md) and [the other sounds he makes](Luigis-Sounds.md). In conversations
he mostly nods.

## What was tested

Most of this is read from the scripts and the sound list of the USA version. In an emulator we started four old and two new phrases by hand and
played the two training scenes, in both versions, and read which recordings the sound chip was given. We can't say what the phrases sound like.

**Where this comes from:** `Sound_SeIdTable` (`0x8038E728`), which turns the numbers in the scripts into sounds: 101 to 220 for the new set, 10
to 78 for the old one (some of these are empty), 1 to 5 for the opening and 81 to 85 for the Toads; `LuigiSe.bms`; events 9 and 10 (numbers 45 and 77) and the
leftover `event26`.
