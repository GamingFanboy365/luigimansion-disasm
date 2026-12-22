# Events

Cutscenes, conversations and many small reactions are driven by text scripts,
one per `Event/eventNN.szp` file. There are 99 of them. They are ordinary
Shift-JIS text with commands in angle brackets, and staff notes in Japanese are
still in them.

A short piece of `event53`, the script that speaks when a Boo is caught:

```
<CASE>"0_0"
<WINDOW>(0)<COLOR>(4)<SPEAK>(0)
<WAIT>(60)
<CLOSEWINDOW>(0)
<END>
```

It opens a message window, sets the text colour, shows line 0 of the message
file, waits 60 frames, closes the window and ends.

- The game knows 131 commands. Some of them no script uses.
- The words between commands are ignored, so the staff could write notes anywhere.
- A script can ask the player a question, count things, set flags, move the
  camera, start music and call other events.
- `OMOTELUIGI` and `URALUIGI` choose the normal or the
  [hidden mansion](Hidden-Mansion.md).

**Details:** [event_scripts.md](../docs/event_scripts.md) (every command),
[japanese_text_disc.md](../docs/japanese_text_disc.md) (translated notes).
