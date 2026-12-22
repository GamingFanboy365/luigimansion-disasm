# Dinner with Mr. Luggs

Mr. Luggs, the ghost in the Dining Room, only gets angry when his plate stays empty. His two waiters see to it
that it does not. This page takes the fight apart, from the candles to the last fireball.

## 1. Light the candles

Mr. Luggs and his food are there from the start, but hardly to be seen. They appear for good when
all the [candles in the room](Candles.md) burn.

## 2. Empty the plate

The food has three portions, and Luigi eats them with the vacuum. The first goes almost at once,
the other two take longer. From right in front of the table the whole meal took about **17 seconds**.

Mr. Luggs ignores Luigi while there is food left.

### The waiters

As soon as the first portion is gone, two waiters set off with a full tray. A waiter who comes
close enough to the table serves, and then **all three portions are back**, whatever was left. In our test the
first one needed 7 seconds, and the second was right behind him.

So eating as fast as you can is not enough. Get rid of the waiters first:

- They are weak: 10 HP each, like a Gold Ghost.
- They only show themselves when something is missing from the plate. Take one bite, then
  wait for them.
- Once the plate is empty, they leave by themselves. When Mr. Luggs is being pulled in, any waiter
  still there disappears.

## 3. Dodge the fireballs

Now he spits fire. There are five rounds, and each has one more fireball than the last:

| Round | Fireballs | Speed |
|---|---|---|
| 1 | 1 | 15 |
| 2 | 2 | 20 |
| 3 | 3 | 25 |
| 4 | 4 | 30 |
| 5 | 5 | 40 |

- **There is only one fireball at a time.** As soon as it is gone, he spits the next. Between two
  rounds he waits 2 to 3 seconds.
- **He aims at where you are** when he spits, not at where you are going. Running
  sideways is enough.
- **A hit costs 10 HP and starts the round again.** All its fireballs come back, but the rounds before
  it stay done.

## 4. Catch him

After the last fireball he collapses, and his [heart shows](Catching-Portrait-Ghosts.md) for 4 seconds. If
he gets up again, he does not start over: from now on there is only round five, and he collapses
after each one.

## What was tested

In an emulator, with the USA version. A small program of ours played, with three short cuts: it switched on
what the candles switch on, it sent the waiters away directly, and in one of the two fights it cleared the
plate directly. Eating and dodging were done with the vacuum and the stick.

| What | Result |
|---|---|
| Eating with the real vacuum, waiters working | the plate was filled up again and again. One try took almost a minute, another had to be stopped |
| The same with the waiters sent away | plate empty after 512 frames, 17 seconds |
| Five rounds, Luigi running from side to side | 1, 2, 3, 4 and 5 fireballs at the speeds above |
| Hits | each one put the round's fireballs back to full |
| After the collapse | heart for 122 frames, 4 times in two fights (120 in the code), then straight to round five |

Catching the waiters with the vacuum was not tried here.

**Where this comes from:** `SaEnFood_UpdateSuckedPortions` (`0x8014BFB0`), `SaEnWaiter_ServeFoodWhenNear`
(`0x8014EE54`), `SaEnEater_SetBulletCountByAnger` (`0x8014B354`), `SaEnEater_UpdateShot` (`0x8014B208`),
`SaEnEater_ExecTaore01` (`0x8014A5E4`), and the file `waiter.prm`.
