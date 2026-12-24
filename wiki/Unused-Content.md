# Unused content

Things that are on the disc or in the program but never appear in the game. This
page is a tour; the evidence for each item is in
[unused.md](../docs/unused.md). A second tour, with furniture, figures and paths, is on
[More unused things](More-Unused-Things.md).

## Pictures and text

- **Japanese ending pictures on the USA disc**, with two captions that were never
  translated: roughly "Hmm... reality was harsh." and "And then... a present
  from the Professor!"
- **Three pictures of Luigi** for the ending: a two-handed V-sign, a dejected
  pose holding a flower, and a smiling one-handed V-sign.
- **A second menu choice for the title screen.** The Japanese version has a finished picture that says "FROM THE BEGINNING", in the
  style of "PRESS START!". Nothing shows it. The USA version no longer has it.
- **A second [blinking letter](The-Title-Screen.md#the-logo-blinks)** on the title screen. The USA version runs it, but transparently.
- **Two [room names](Names-on-the-Screen.md)**: a second "Butler's Room" and "Roof".
- **A third question in [Melody's quiz](Melodys-Quiz.md#the-question-nobody-hears)**, about the name of her own song,
  with a piece of music to go with it.
- **A debug script for the lab** (`event26`) with a complete Japanese draft of
  the conversation.
- **Three search lines.** Luigi has three finished lines about furniture that no piece uses.
  See [Searching things](Searching-Things.md#lines-nobody-can-hear).

## Whole maps

- **A test house and three other Gallery halls.** They are complete, and they
  still load when forced in an emulator. See [Maps](Maps.md#maps-the-game-never-loads).

- **Seven backdrops** that the screen layouts ask for but that are not on the disc.
  Two of them are called `bg_luigi_1` and `bg_gallery`.
- **A spare font** with plain letters, 12 pixels wide.
- **A crash report** of the developers' own table tool.

## Models and animations

- **A crouching Luigi.** An older copy of Luigi, dated 16 June 2001, is still on the
  disc, and the game never opens it. It has animations the final Luigi lacks:
  crouching down, waiting, walking and turning while crouched.
- **67 movements** the game has no way to ask for. See [Movements nobody sees](Movements-Nobody-Sees.md).
- **Skins nobody wears,** among them [a green Toad](One-Body-Many-Ghosts.md#skins-nobody-wears).
- **Older copies of eight more things**, among them the heart, the poison mushroom,
  the flashlight and the vacuum.
- **An `Effect` folder** with early copies of files that ship elsewhere,
  including a door file about six times as large as the final one.
- **An alternate version of one room** used by two of the smaller maps.

## Effects

- **Ten particle effects** no code or script names, among them three called
  `element_test1`. Two others are asked for but missing, one of them a horn's
  music note.

## Music and voices

- See [Music and sound](Music-and-Sound.md#music-you-never-hear).
- **Twelve recordings of [Luigi's voice](Luigis-Sounds.md#never-heard)**, and most of an older set of
  [phrases for the Professor](How-Characters-Talk.md#the-professor).
- **57 more recordings** and a Mario tune: [Sounds nobody hears](Sounds-Nobody-Hears.md).
- **Settings** the game never looks at: [Settings that do nothing](Settings-That-Do-Nothing.md).

## Code that can never run

- **Four ways to change the picture.** A curtain, a zoom, a fading image and one that shrinks like an old television being switched off. See
  [Fades and wipes](Fades-and-Wipes.md#four-that-nobody-can-see).
- **An opponent with a Poltergust.** A Mario and a second Luigi, both steered by the computer, can chase Luigi, hurt him and suck him into
  their vacuum. See [The ringleader](The-Ringleader.md).
- **A clock on the screen.** With "AM", a colon and a light that runs around it. It is loaded in every game and never shown. See
  [the clock](The-Clock.md#the-clock-nobody-sees).
- **Three button codes.** The game sets up three secret codes when it starts:
  L R L R, Up Up Down Down, and Left Left Right Right. Each was meant to switch
  something on and off, but nothing checks them any more, so we don't know what.
- **Scenes by the clock.** An event could be limited to a part of the play time, but no
  event on the disc uses it. See [What starts a scene](What-Starts-a-Scene.md#never-used-scenes-by-the-clock).
- **Ghosts that wait for each other.** A switch would keep a beaten ghost on the vacuum until all the others there are beaten too.
  Nothing turns it on; see [several ghosts at once](Several-Ghosts-at-Once.md).
- **Two ghosts nobody calls.** The blackout list has two Ceiling Surprises for hallway 54, but the name of their group is
  missing a letter. See [Ghosts on the ceiling](Ghosts-on-the-Ceiling.md#two-that-never-come).
- **Luigi's fear.** The heart on the screen could beat faster when Luigi was frightened, in four levels. Nothing frightens him any more.
  See [The heart on the screen](The-Heart-on-the-Screen.md#the-fright-that-was-cut).
- **A third control setting** with the two sticks swapped. It works, but no menu offers it. See [Controls](Controls.md#the-third-setting).
- **Two-player views.** The program can set up a second player's view, but the
  count of extra players is never raised. Forcing it in an emulator ran without
  crashing.
- **Depth of field.** A blur pass is called every frame and always leaves at once.
- **Hose bulge.** The vacuum hose can bulge, but every caller asks for it in a way
  the function refuses.
- **Draining without pulling.** A switch would make a caught ghost lose 1 HP
  every 30 frames even if you don't pull. Nothing sets it.
- **Names for everything Luigi can do.** Lists of plain words such as `Tiptoe`,
  `WaitVeryAfraid` and `Bitten` label his poses and states, probably for a debug
  display that is gone.
- **More ways to be sucked in.** The program can draw ten more ways of pulling a ghost
  [into the vacuum](Into-the-Vacuum.md#never-used) than it uses. Two of them run backwards.
- **Two kinds of hits.** Luigi has a [flinch and a jump](When-Luigi-Is-Hit.md) that no attack asks for.
- **A crouch.** Luigi can still crouch, duck under hits and stay calm when
  something jumps at him, but no button does it and he has no animation for it. A
  roll that belonged to it can't start any more. See
  [Luigi's moves](Luigis-Moves.md).
- **A list that shows everything.** A switch in the Game Boy Horror's list shows all 22 ghosts at once. See
  [the item and ghost lists](The-Item-and-Ghost-Lists.md#a-switch-for-everything).
- **Forced fire breath** for Bowser, **a hand-moved shadow light** and **opening
  every gate** in a minigame: all have switches that are never set.

See also [Debug features](Debug-Features.md).
