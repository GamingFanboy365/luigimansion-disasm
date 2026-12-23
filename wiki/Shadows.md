# Shadows

Luigi's shadow on the floor has his nose and his cap. It is not a painted blob: the game works it out anew in every frame.

## How it works

Before the game draws the room, it looks at the room once **from the place of a light**. What the light can't see lies in shadow. That first
picture is never shown. It has the size of a full screen, 640 by 480.

Only **one light at a time** can cast these shadows. Which one depends on where you are:

| When | The light that casts the shadows |
|---|---|
| Luigi's [flashlight](Flashlight.md) is on in a dark room | the flashlight |
| the room is lit | an invisible light, far outside the room and higher up |
| [lightning](Lightning-Breath-and-Scares.md#lightning) flashes | the flash. Its shadows are darker and fade out at the end |
| the projector in the Projection Room is running | the projector |

- **Your flashlight makes the shadows of others, not yours.** In the dark the light shines from Luigi's own hand, away from him. In our pictures he had no shadow then. In
  the lit room he had one.
- **The invisible light turns with the camera.** It is aimed at the spot the camera looks at. In most rooms its angle depends on where that spot is in the room, but it never leans more
  than about 30 degrees to the side.
- **Against the light there are none on characters.** When the camera looks almost straight into the light, the game leaves out the shadows that would fall on Luigi and the ghosts.

## Two switches for the scripts

The [event scripts](Events.md) can change the shadows of each character. There are two switches, one for each direction:

| Command | What it does |
|---|---|
| `MASKOFF` | the character casts no shadow |
| `SHADOWOFF` | no shadows fall on the character |

The names are easy to mix up. `SHADOWOFF` alone does **not** remove Luigi's shadow from the floor. We tried both in the lit Billiards Room: with
`MASKOFF` his shadow was gone, with `SHADOWOFF` it stayed.

`SHADOWOFF` is in 51 of the 99 scripts, among them the [phone calls](The-Telephones.md). `MASKOFF` is in only 6. One of them uses it for three ghosts, and the developers
wrote a note next to it: 床に落ちる影を消す, "remove the shadow that falls on the floor".

- 床 (ゆか, *yuka*) = floor
- 落ちる (おちる, *ochiru*) = to fall
- 影 (かげ, *kage*) = shadow
- 消す (けす, *kesu*) = to erase, to switch off

## A leftover

The code has a switch to [turn the shadow light by hand](Debug-Features.md), with the controller.

## What was tested

In an emulator, with the USA version: pictures of Luigi in the Billiards Room, dark and lit, with each switch on and off. We also read from memory whether the
flashlight or the invisible light was in use. We set the switches with a small program of ours.

Only read from the code: the lightning, the projector, the angle, the camera that looks into the light, and that `SHADOWOFF` keeps shadows off a character.

**Where this comes from:** `MainGame_DrawLightDepthPass` (`8005EF84`), `LightEye_PlaceForDepthPass` (`80029488`), `LightEyeCtrl_Update` (`80029050`),
`LightEyeCtrl_CalcAnglesFromRoom` (`80028B74`), `Furniture_UpdateLampInDark` (`80036614`), `Character_DrawSilhouetteAll` (`80060D44`) for `MASKOFF`, and
`Character_DrawAll` for `SHADOWOFF`.
