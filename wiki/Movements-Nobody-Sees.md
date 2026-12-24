# Movements nobody sees

Every character comes with a set of movements. The game never plays a movement by name: it asks for "movement 3 of this character", and a
table says which file that is. If a movement is missing from the table, nobody can ask for it.

We went through all the tables again. The characters have **1,373** movements between them, and **67** of these are in no table. They are
on the disc of every copy, complete, in the USA and in the Japanese version alike. Some of them are copies or leftovers of cutscenes. Others look like
plans that were dropped.

So we changed the table in the running game, and let it play them.

## What they look like

Times are for one run through, at 30 frames a second.

| Character | Movement | Length | What it shows |
|---|---|---|---|
| Mr. Luggs | `attack02` | 1.1 s | swells up, then throws himself forward with his mouth wide open |
| | `fly01` | 1.2 s | hovers and swings his arms |
| | `wait02` | 1.3 s | throws an arm up with his mouth open, like a big yawn |
| Sir Weston | `taore` | 1.3 s | throws up his arms and falls flat on his face |
| | `okiru` | 1.9 s | gets up again |
| | `frafra` | 1.2 s | hangs there with his arms down, dazed |
| | `damage` | 1.9 s | doubles over, as if hit |
| Miss Petunia | `hide` | 1.1 s | sinks low, springs up high and turns over in the air |
| Neville | `ou` | 0.5 s | lunges forward with both arms out |
| Lydia | `poze` | 2.7 s | turns right round and strikes a pose |
| Slim Bankshot | `chance` | 1.0 s | grows out of the floor and spreads his arms |
| | `nigeru01` | 0.4 s | shrinks down in a hurry |
| Henry and Orville | `fuyuu` | 1.0 s | float |
| | `kuyasii` | 1.0 s | shake with anger |
| | `noru2`, `noru3` | 0.5 s each | sit with the knees pulled up, leaning to one side, then to the other |
| One of The Floating Whirlindas | `kamae` | 1.0 s | raises the arms, then bends far over |
| Professor E. Gadd | `run` | 0.3 s | runs |
| | `walk01`, `walk02` | 0.5 s each | walks, in two ways |

## What the names tell

The names are Japanese, and they fit the pictures well:

| Name | Japanese | Meaning |
|---|---|---|
| `taore` | 倒れ (taore) | falling over |
| `okiru` | 起きる (okiru) | to get up |
| `frafra` | フラフラ (furafura) | dizzy, unsteady |
| `nigeru` | 逃げる (nigeru) | to run away |
| `fuyuu` | 浮遊 (fuyū) | floating |
| `kuyasii` | 悔しい (kuyashii) | annoyed at having lost |
| `noru` | 乗る (noru) | to ride, to get on |
| `kamae` | 構え (kamae) | a stance |
| `warau` | 笑う (warau) | to laugh |
| `biribiri` | ビリビリ (biribiri) | the tingle of an electric shock |

More of them are in [Japanese names](Japanese-Names.md).

## The ones we did not see

- **Chauncey** has four: `futtobi` (sent flying), `sakki` (menace), `yuusei` (having the upper hand) and `ressei` (getting the worst of it). The game stopped answering when we made him in the
  Billiards Room.
- **The Purple Puncher and Flash** have a laugh, and **the Ghost Guys** a sulk (`kuyasi`). They played, but the ghosts were only balls of light at that moment.
- **The Boos, King Boo, Bowser's body and the hearts** have an electric shock, `biribiri`.
- **Mario** has nine, in the body made for [the ringleader](The-Ringleader.md): picking up a telephone, talking and hanging up, looking at a Game Boy, a nod, thinking and
  standing on a ladder. That was read from the names (`tel_st`, `tel_lp`, `tel_ed`, `lokgb_st`, `lokgb_lp`, `lokgb_ed`, `nod_01`, `think_01`, `ldr_wt_e`).
- The rest are small parts, such as the vacuum's head, and older copies of cutscene movements.

## What it may mean

This part is our reading. Sir Weston has a whole set: hit, dazed, down, up again. That looks like a fight in which he could be knocked over. In the
[real one](Sir-Westons-Ice.md) his ice melts and he never falls. The Professor's running and walking fit a scene in which he crosses the lab.

A movement that is in the table is not certain to be used either. These 67 are only the ones the game has no way to ask for.

## What was tested

The first table was made in an emulator, with a small program of ours. It placed the character beside Luigi in the Billiards Room and pointed one entry of the character's table
at the unused movement. The game did the rest, and we looked at its pictures. The descriptions are ours. The list of the 67 comes from comparing the tables with the files,
in both versions.

**Where this comes from:** `MotionTbl_ByObjType` (`8034A6C4`), `CharArc_Table` (`8034E46C`), `ObjType_Table` (`8033B590`), `Character_SetAction` (`80068238`) and
`Mission_SpawnCharacter` (`800E977C`). The function names are ours. The complete list is in [unused.md](../docs/unused.md).
