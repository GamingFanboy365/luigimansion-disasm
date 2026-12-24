# The Professor's first lesson

The scenes of the game are scripts, and the lines on the screen come from separate files. In many scripts the writers left their **first draft** in Japanese next to
the number of each line. The game never shows it ([more of them](The-First-Drafts.md)). In the two scripts for the [Training Room](Training-Room.md) the draft tells of a vacuum that worked a little differently.

## What he was going to say

| Draft (Japanese) | In English | In the finished game |
|---|---|---|
| Ｒのおしこみぐあいで、吸いこむつよさもかわるぞ。 | How far you press R changes how hard it sucks. | gone. "Ghosts are mysterious beings..." |
| あんまり、吸いこみ続けてるとオーバーヒートするがの。ちゅういしてな♪ | Keep sucking too long and it overheats. Be careful ♪ | gone. "So you'd better use this!" |
| メインの３Ｄスティックで、ライトをあててみい。 | Shine the light on them with the main 3D Stick. | gone. The advice is now about the stunned ghost and the R Button |
| Ｃスティックをオバケと、はんたいのむきにたおすんじゃ。 | Tilt the C Stick away from the ghost. | "Tilt the **Control Stick** in the direction opposite the ghost." |
| きょうのうんせいは、だいきちじゃ！ | Today's fortune: excellent luck! | "I'd say you're ready to look for your brother now!" |
| しんでしまうとはなにごとじゃ！ | What do you mean by dying on me! | "Luigi, that was a sorry effort!" |

The finished Japanese text has lost the same things as the American one.

## Three ideas, and what is left of them

**The strength of the pull.** This one is still in the game, only nobody mentions it: see [how far to press R](How-Far-to-Press-R.md).

**Overheating.** This one was taken out, but not completely. The program still keeps a hidden tank for the vacuum, a grey colour to show it and a lock that
switches the vacuum off for a second. Nothing ever empties the tank. See [the element meter](The-Element-Meter.md#the-tube-was-made-for-the-vacuum-too).

**The sticks the other way round.** In the draft the main stick aims the light, and the C Stick pulls. That means the C Stick would also be the one that
walks. The program can still do exactly that: it is the third [control setting](Controls.md#the-third-setting), number 0, which no menu offers. So the
forgotten setting is probably how the game was once meant to be played.

## A name on the way

In the draft the vacuum is called オバケバキューム (*obake bakyūmu*, "ghost vacuum"). In the finished Japanese game the two words have grown together:
オバキューム (*obakyūmu*). The American name is Poltergust 3000.

## What was tested

The drafts were read from the scripts of both versions, where they are the same, and compared with the finished text of both. The link between the draft and the third control
setting is our own reading. How the setting works was tested; see [Controls](Controls.md).

**Where this comes from:** the scripts and texts `event09` (first visit) and `event10` (later visits), and `PlayerInput_FillDefaultConfig` (`0x80081098`) for the third setting.
