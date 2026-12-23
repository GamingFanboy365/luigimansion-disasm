# Miss Petunia's bath

Miss Petunia sits behind the shower curtain in the bathroom upstairs. She can't move and barely fights back, but she won't show her heart until Luigi
spoils her hot bath with ice.

## One splash of hot water

[Open the curtain with the vacuum](Things-That-Wake-a-Ghost.md#curtains), and this happens:

1. **She appears** within a second and is startled, for 50 frames (1.7 seconds).
2. **She sprays hot water** once, straight at the place where Luigi stands. If it hits, it costs **5 HP**.
3. **After that she goes back to her bath.** She has no other attack. In our test Luigi then stood in front of her for a minute and a half, and lost nothing more.

So there is only one moment to be careful: right after the curtain opens. The game aims once, and touching her never hurts.

## Ice

One touch of [ice](Fire-Water-and-Ice.md) is enough. The shower stops, she shivers, and her heart shows at once.

| | How long the heart shows |
|---|---|
| nobody shines a light on her | 90 frames (3 seconds) |
| the [flashlight](Flashlight.md) is on her | about 4 to 8 seconds in our tests |

- **The curtain has to be open first.** Before that, ice does nothing.
- **Not while she is being pulled.** Ice has no effect then.
- **It works again and again.** If she gets away, she comes back to the same place after about 2 seconds, and another touch of ice brings the heart back. She doesn't spray again.
- **She doesn't come back while Luigi stands within 100 units of her place.** Step back a little.

She has 100 HP. The vacuum may be up to [60 degrees](Vacuum-and-Damage.md#pulling-the-right-way) off, so she is easy to aim at. But she
[pulls as hard as any portrait ghost](Rumble.md).

**Finding her:** she is only visible while Luigi has his back to her. In our test she was there as soon as he had turned away, and faded within a second when he
looked in her direction again. While she shivers, you can always see her.

## What was tested

In an emulator, with the USA version. A small program of ours put Luigi in the bathroom and set the switch that the open curtain sets. In one run he
only stood there. In one he turned around with the real stick, to see when she shows up. In another he sprayed real ice at her every 17 seconds, six times: the heart came every time. The curtain itself was opened with the real vacuum
in an earlier test, see [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md).

The 90 frames without a light, the 100 units and the rule about ice before the curtain are read from the code.

**Where this comes from:** the class `AIShower`: `AIShower_ExecBibiri` (startled), `AIShower_EnterSprayWater` (the spray), `AIShower_StartColdOnIceHit`
and `AIShower_ExecCold` (the ice), and her settings file `fat.prm`. The function names are ours.

See also: [the shadow on her curtain](Living-Pictures.md), [things that wake a ghost](Things-That-Wake-a-Ghost.md), [reading a ghost's heart](Reading-a-Ghosts-Heart.md).
