# Japanese text in the disc data files (GLME01)

This page covers Shift-JIS Japanese text stored as text in the USA disc's data
files, including text inside Yay0 and RARC archives. Strings in `main.dol`, and
Japanese that only appears as pixels in textures (the `Ending/*.bti` captions),
are covered in `docs/japanese_text.md`.

All translations are our own. Uncertain readings are marked **(?)**. Line
numbers count from 1 within the decompressed member.

## How it was found

`tools/sjis_scan.py` walks the extracted disc (`files/`). It decompresses Yay0,
walks RARC archives (including archives nested inside archives) with
`tools/formats/rarc.py`, and scans every buffer for runs of valid Shift-JIS.
Model, texture, audio and video data often decode as plausible Shift-JIS, so a
run is reported only if it reads like Japanese. It must contain kana, it must
avoid rare kanji, orphaned small kana and long repeats, and it must be
NUL/line/length delimited or long. The tool's docstring lists the exact rules.

    python3 tools/sjis_scan.py path/to/files --summary   # counts per member
    python3 tools/sjis_scan.py path/to/files --lines     # one row per Japanese line

On GLME01 it reports 83 runs in 81 members (80 archives). With `--lines` that
is 1,264 lines containing Japanese characters. A few of them hold only an
ideographic space.

| Where | Members | Japanese lines | What it is |
|---|---|---|---|
| `Event/eventNN.szp:eventNN/text/eventNN.txt` | 78 event scripts | 1,171 | Developer comments, labels, and draft Japanese dialogue that follows `<SPEAK>(n)` tags |
| `Event/event26.szp:event26/message/message26.csv` | 1 | 89 | A complete Japanese message file, the only one on the disc (87 Japanese lines, plus two `dummy` lines padded with an ideographic space) |
| `Kawano/res_slct.szp`, `Kawano/res_save.szp` (`.blo` layouts) | 2 | 4 | Default text-box text, the Japanese twin of "Up to Area 3" |
| `Event/event39.szp:.../message39.csv` (not reported) | 1 | 1 | Only full-width brackets `（…）` around a name in English text |

Checked and found free of Japanese:

- Every JMP table string field (638 tables, `tools/formats/jmp.py`).
- All file and archive-member names.
- All other English `message*.csv` files.

The scan's rejected candidates were all binary. They came mostly from
`Ending/h_P0*G.bti`, `Movie/pikminS.h4m`, `*.mdl` vertex data and the
`Iwamoto/map*` `.bin` files. One was a run of counting u16 values in
`Ajioka/ADemo/opeg.szp:opeg/entergate.sls` (`0x4987`), which happens to
spell the JIS table in order (`　、。，．・：；…`).

## Is it loaded by the USA build?

- **Event scripts.** `main.dol` opens events through `/Event/event%02d.szp`.
  Each map's `jmp/eventinfo` table has an integer field (hash `0x1796DED`)
  whose values match the event numbers present on the disc. We read it as the
  event number. Every event archive listed below is named by at least one map
  this way, except **event26**. On disc, only `event00` (an empty archive),
  `event26` and `event62` (whose two files are stubs) are named by no map. The USA game
  shows only English, so the Japanese inside loaded scripts is evidently
  skipped by the script reader: a `<SPEAK>(n)` tag picks message `n` from the
  event's (English) message file, and the Japanese after the tag is a leftover
  note of the original line. We have not traced the script parser itself.
- **Kawano layouts.** The USA `main.dol` names `/Kawano/ENGLISH/res_slct.szp`
  and `/Kawano/ENGLISH/res_save.szp`, never the plain `Kawano/res_slct.szp` or
  `Kawano/res_save.szp`. The Japanese layouts are therefore not loaded. Their
  `ENGLISH` copies carry `Up to Area 3` in the same text boxes.

## Highlights

- **A Japanese message file and a debug lab script (event26).** `event26` is
  named by no map. Its script starts with `デバグ用` ("for debugging"), then
  four `FLAGON`s, then a copy of the lab script from event08. Its message file
  is a full Japanese draft of the Professor's lab dialogue. The menu includes
  `うらやしきにいく` ("go to the hidden mansion"), and the event08 script
  that ships has the same `"urayasiki"` choice. See below.
- **Draft dialogue preserved after `<SPEAK>` tags.** 323 lines. Examples:
  - The fortune-teller's reading of Mario's letter (event36):
    `「はかせに　きを　ゆるすな」`, "Don't trust the Professor." At this point
    the English message file of the same event warns about King Boo instead.
  - Toad says there is `井戸の底に恐ろしいものが・・・！`, "Something
    terrible at the bottom of the well...!" (event04).
  - In event01 the Professor has been squatting in Luigi's mansion,
    believing it empty.
- **Names and dates.** Several notes are signed or mention people:
  - Signed: 中嶋 (Nakajima; events 11/42/80, 39, 44, 50, 64, 85),
    高橋 (Takahashi; events 44, 45) and 足助 (Asuke; event88, and as
    `足助っち` in event74).
  - Named as setting counters from the program side: 佐藤 (Sato; event53) and
    岩本 (Iwamoto; event77).
  - 朝川 (Asakawa) labels four sound effects (events 03, 38, 65, 69).

  The dates are 7/21 "Saturday night" (event01; 21 July 2001 was a Saturday),
  7/28 (event64), 08/15 (event39) and 08/17 (event29). They fit the Feb–Sep
  2001 CVS dates in `unused.md`.
- **"From the American version."** event02 has `<WAIT>(30)アメリカ版より`
  twice, each between `!!!` marker lines. It looks like a timing taken over
  from the US version **(?)**.
- **Working names.** The notes and draft lines use these names:
  - the Professor as `オヤ・マー博士` (Professor Oya Mā);
  - a ghost `ロザンナ` (Rosanna), described as `シャワー豚` "the shower pig",
    with a note that the name may change once official (event39);
  - the fortune-teller as `ミエール` (Miēru) **(?)** (event04);
  - the bosses as `ボスクッパテレサ` (the Bowser-Boo boss),
    `ジャンボテレサ` (Jumbo Boo), `影ボス` (shadow boss), `赤ちゃんボス`
    (baby boss) and `ボステレサ` (boss Boo);
  - `ツボーン` (Tsubōn) **(?)**;
  - the twins' father keeps `ちちの　こそだて　にっき` ("Father's
    Child-Rearing Diary", event56).
- **Script-language notes.** The comments document tags we have not traced
  yet:
  - `COUNTJMP2` (events 53, 77), `CHECKTELESA` (events 16, 73, 96) and
    `CANCEL` ("a new product", event64);
  - event66's frame-budget notes for `BOSS_FIRE_WAIT_TIME` and
    `BOSS_FIRE_STOP_TIME`.

## event26: debug lab script and Japanese message file

Archive `Event/event26.szp` holds `event26/text/event26.txt` (40 Japanese lines)
and `event26/message/message26.csv` (94 lines: 87 Japanese lines, plus
`dummy` placeholders on lines 6, 9–11, 13, 36 and 37). No map's `eventinfo` names
event 26, and the shipped lab script is event08 (map1). Most of event26.txt's
comments also appear in event08 and are listed there. The lines unique to it are in
the event26 section further down. The message file, in passages:

| Lines | Japanese | English |
|---|---|---|
| 1–5 | さて、これから　どうする、ルイージくん？ / トレーニング / ギャラリーにいく / やしきにいく / いってみるか！ | "Now then, what will you do, Luigi?" / Training / Go to the gallery / Go to the mansion / "Shall we go?" |
| 7–8 | きを　つけて　いくのじゃぞ！ / いきて　かえれよ、ルイージくん！ | "Mind how you go!" / "Come back alive, Luigi!" |
| 12–17 | やってみるか！ / ・・・そうか。 / キミの　なまえは　ルイージと　いうのか。 / ここで　あったのも　なにかの　えん、 / こんごとも　よろしくな、ルイージくん！ | "Want to give it a try?" / "...I see." / "So your name is Luigi." / "Meeting here must be fate, so..." / "...I look forward to working with you, Luigi!" |
| 18–25 | ん？　そんなことより / ここは　いったい　ぜんたい　なんなのか / おしえてくれ、じゃと？ / ここは　にちや　オバケの　けんきゅうに / あけくれている　この　わしの　すみかじゃ。 / またの　なを・・・ / オヤ・マーはかせの　オバケけんきゅうじょ！ / ・・・りゃくして　ラボなのじゃ。 | "Hm? Never mind that, you want me to tell you what on earth this place is? This is my home, where I spend day and night researching ghosts. Also known as... Professor Oya Mā's Ghost Research Institute! ...The Lab, for short." |
| 26–35 | それは　そうと　とつぜん　やしきが　プレゼントされたと　いうのは　おかしな　はなしじゃな・・・。 … わしは　はたちのころから　ここに　すんでいるから　わかるが　あんな　やしきは　つい　このあいだまで　かげも　かたちも　なかったんじゃ。　きつねにでも　ばかされたんじゃ　ないかの？ | "Anyway, being suddenly given a mansion is a strange story... Do you really see that as a real mansion? I've lived here since I was twenty, so I know: until just recently that mansion was nowhere to be seen. Haven't you been tricked by a fox?" |
| 38–51 | まっていたぞ、ルイージくん！ / どうやら　キミの　にいさんは、 テレサの　むれの　ふしぎな　ちからで　どうにか　されてしまった　ようじゃな。 … テレサどうし　きょうめいして　ふしぎな　ちからを　はっきするのじゃ。 | "I've been waiting, Luigi! It seems your brother has been done something to by the strange power of a swarm of Boos. Poor fellow... Well, they don't seem to eat people... but who knows what became of him? Some never come back, you know. I hear Boos grow stronger the more of them gather. They resonate with one another and give off a strange power. Your brother must have fallen to it." |
| 52–60 | もし　キミが　にいさんを　すくいたいのなら　みちは　ひとつしか　ない！　テレサを　１ぴき　１ぴき　つかまえていき　ふしぎな　ちからを　よわめていくのじゃ！ … フェッ、フェッ、フェッ！ | "If you want to save your brother, there's only one way! Catch the Boos one by one and weaken that strange power! But Boos are shy, true to their name (テレ, "shy"), and good at hiding. Half-hearted efforts won't even find them... Heh, heh, heh!" |
| 61–75 | その　ゲームボーイ・ホラーには　かくされた　きのうが　ある。 … ・・・そのなも　「テレサレーダー」！ … Ｃスティックと　メインスティックを　うまく　つかうのが　テレサを　つかまえるコツじゃ。 | "No need to look so glum. That Game Boy Horror has a hidden function. Expecting something like this, I secretly prepared it... It's called the 'Boo Radar'! If a Boo is hiding nearby it flashes red to tell you. Use it to search the whole mansion, Luigi! Don't overdo it, relax, one at a time. Using the C Stick and the main stick well is the trick to catching Boos. Remember that!" |
| 76–84 | さて、と。 / ところで・・・ / ゆめか　はたまた　まぼろしかも　わからぬ　こんな　オバケやしきを　プレゼント　されても　ちっとも　うれしくないな〜！ / … キミそっくりで　あかい　ふくを　きた　わかものを　もうひとり　みかけたのじゃが … | "Well now. By the way... Being given a haunted mansion like this, dream or illusion, is no fun at all! Speaking of bad luck, I saw another young man who looked just like you, in red clothes, but he dashed off before I could speak to him and hasn't come back." |
| 85–93 | なに・・・？ / それは　キミの　にいさんなのか？ / ・・・これは　えらいことじゃ！ … ・・・わかった、わしが　ひとはだ　ぬぐ。 / オバケの　あしらいかたを　おしえてやろう。 / ついてくるんじゃ、ルイージくん！ | "What...? That was your brother? ...This is serious! Anyone with no means of fighting ghosts is a perfect target for them. Hurry and go save him! ...All right, I'll lend a hand. I'll teach you how to deal with ghosts. Follow me, Luigi!" |
| 94 | うらやしきにいく | Go to the hidden mansion (裏屋敷, "back mansion") |

`<COLOR>(n)` tags around names are left out of the Japanese column. Passages
marked … are abridged in the Japanese column but translated in full.

## Kawano layouts (not loaded by the USA build)

| Archive:member | Offset | Japanese | English | Notes |
|---|---|---|---|---|
| `Kawano/res_slct.szp:select/blo/file_select_1.blo` | `0x9C9`, `0xF79`, `0x1529` | `エリア３まで` | Up to Area 3 | Default text of the `TBX1` text boxes `plce`, `2lce`, `3lce` (font `newfont.bfn`), one per save file. The string follows a u16 byte length (`0x000C`). |
| `Kawano/res_save.szp:save/save_2.blo` | `0x1F5` | `エリア３まで` | Up to Area 3 | Text box `1plc`. |

The `Kawano/ENGLISH/` copies that the USA build loads hold `Up to Area 3` in
the same boxes. The text is presumably replaced at run time with the save's real
progress **(?)**.

## Event scripts

One section per script, in event order. A line that appears in several
scripts is listed once, where it first occurs, with "also in". `(×N)` means
that line occurs N times in that script. Rows such as `1匹より少ない …
12匹より少ない` stand for a numbered series. Notes:

- **draft line**: Japanese text after a `<SPEAK>(n)` tag, a leftover of the
  original line. It is often only the first words.
- **section header**: free text the script uses as a heading or label.

`<WINDOW>(n)<COLOR>(n)` prefixes are dropped from the Japanese column. The
eventinfo map numbers come from each map's `jmp/eventinfo` table (map2 is the
mansion). The `Line` column counts lines in the decompressed `.txt` member.


### event01

`Event/event01.szp:event01/text/event01.txt`: 27 Japanese lines; eventinfo: map2. Opening scene in which Luigi meets the Professor. The draft lines have the Professor living in Luigi's mansion as a squatter.

| Line | Japanese | English | Note |
|---|---|---|---|
| 4 | `懐中電灯オフ` | flashlight off |  |
| 7 | `武器（ライト含む）` | weapons (including the light) |  |
| 15 | `<ACTOR>"dm_luigi"<ALPHAF>(255)ルイジ出現` | Luigi appears | ルイジ, short spelling |
| 22 | `//床に落ちる影を消す` | // remove the shadow cast on the floor |  |
| 27 (×2) | `//カメラ` | // camera | section header; also in event61 |
| 30 (×2) | `//ライト` | // light | section header; also in event61 |
| 33 (×2) | `//ルイージ` | // Luigi | section header |
| 41 (×2) | `//おばけ` | // ghosts | section header; also in event07 |
| 45 (×2) | `//博士` | // Professor | section header |
| 61 | `//以下、タイミング合わせに影響` | // what follows affects the timing |  |
| 80 | `<LEVSE>(8)//博士の掃除機の音` | // the Professor's vacuum sound |  |
| 107 | `<SPEAK>(2)イタタタ・・・` | Ow, ow, ow... | draft line, Professor |
| 111 | `<SPEAK>(3)・・・なんじゃ、なんじゃ。ひとの屋敷にかってに、あがりこんで・・・まったく` | ...What's this, what's this. Barging into someone's mansion without asking... honestly. | draft line |
| 115 | `<SPEAK>(4)えっ、キミが、この屋敷のもちぬし！？なまえはルイージ？　ぜんぜん、しらなんだ…。` | Eh, YOU own this mansion!? Your name is Luigi? I had no idea... | draft line |
| 120 | `<SPEAK>(5)・・・わしか？わしは、オバケけんきゅうか、オヤ・マー博士。` | ...Me? I'm a ghost researcher, Professor Oya Mā. | draft line; the Professor's Japanese name |
| 125 | `<SPEAK>(6)あきやだと思って、ここにながい間、すみついておった。　いや〜、スマン、スマン。` | I thought it was an empty house and have been living here a long time. Oh, sorry, sorry. | draft line: here the Professor lives in Luigi's mansion |
| 130 | `<SPEAK>(7)ここはオバケ屋敷として、ゆうめいでな…けんきゅうに、ちょうどよかったんじゃ。まあ、ゆるしてくれ。` | This place is famous as a haunted house... just right for my research. Well, forgive me. | draft line |
| 136 | `//第二部突入` | // entering part two |  |
| 161 | `<CLOSEWINDOW>(0)　7/21土曜の夜` | (CLOSEWINDOW) 7/21, Saturday night | dated note; 21 July 2001 was a Saturday |
| 181 | `<SPEAK>(9)お〜っと、のんびりしとるヒマはないわい。` | Whoa, no time to dawdle. | draft line |
| 186 | `<SPEAK>(10)ルイージくん、ひとまず、わしの後について来るんじゃ！！` | Luigi, for now, follow me!! | draft line |
| 207 | `//終了` | // end | also in event02 |

### event02

`Event/event02.szp:event02/text/event02.txt`: 26 Japanese lines; eventinfo: map4. The Professor turns a captured ghost into a painting, then the treasure tally.

| Line | Japanese | English | Note |
|---|---|---|---|
| 4 | `<FLAGON>(7)初期地下ラボ終了フラグ` | end flag for the first basement-lab visit |  |
| 19 (×2) | `判別！` | check! |  |
| 50 (×2) | `<SPEAK>(2)ひょいとつまんで・・・` | Pick it up, just like that... | draft line, the Professor converting a ghost |
| 55 (×2) | `<SPEAK>(3)いっきにプレ〜ス！` | Press it all at once! | draft line |
| 60 (×2) | `<SPEAK>(4)おつぎは、あっしゅく〜！` | Next, compre~ess! | draft line |
| 65 (×2) | `<SPEAK>(5)フタをしめたら・・・いっちょうあがり、と！` | Close the lid and... one order, done! | draft line |
| 72 (×2) | `<WAIT>(30)アメリカ版より` | from the American version | note on a WAIT(30) between !!! markers **(?)** |
| 76 (×2) | `<SPEAK>(6)フム・・・・・・` | Hmm...... | draft line |
| 88 (×2) | `<ACCOUNT>精算コール` | (ACCOUNT) settle-up call | the treasure tally |
| 99 | `デフォルト` | default | section header; also in event08, event28 |
| 101 (×2) | `<SPEAK>(0)よくぞ　ぶじに　もどってきた、ルイージくん！` | Welcome back safe and sound, Luigi! | draft line |
| 110 | `初期` | first time | section header |
| 128 | `<FLAGON>(9)終了判定` | end check | flag comment |
| 133 | `//ルイージ&博士行動開始` | // Luigi & Professor start moving |  |
| 150 | `//機械行動開始` | // machine starts moving |  |
| 187 | `<SPEAK>(7)よし、さっそく　こんかいの　けっかを　みてみると　するか！` | Right, let's see how you did this time! | draft line |

### event03

`Event/event03.szp:event03/text/event03.txt`: 33 Japanese lines; eventinfo: map2. Pianist ghost and her music quiz.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `ピアニスト` | pianist | header; also in event78 |
| 16 | `<WAIT>(15)ライトしまいモーションのMAX数` | max. frames of the put-away-flashlight motion | wait comment; also in event15, event17, event22, event24, event32, event39, event45, event50, event55, event56, event57, event58, event59, event60, event61, event63, event68, event73, event84, event93, event94 |
| 20 | `出現した時` | when she appears |  |
| 30 | `<WAIT>(120)音楽待ち` | wait for the music |  |
| 32 | `最初の会話` | first conversation |  |
| 34 | `<SE>(223)朝川君` | Asakawa | SE label: a surname with -kun |
| 50 | `<SPEAK>(2)では、いきますわ・・・・・・。` | Well then, here I go...... | draft line |
| 53 | `<FLAGON>(90)楽器の演奏をやめるフラグ` | flag that stops the instrument playing |  |
| 54 | `<FLAGON>(195)メッセージスキップ` | message skip |  |
| 58 | `演奏開始` | start playing |  |
| 86 | `<SPEAK>(23)なにを　イメージしたか　わかります？` | Can you tell what I was picturing? | draft line |
| 88 (×3) | `<BGM>(30)会話ＢＧＭ` | conversation BGM | also in event24, event33, event36, event38, event82, event89 |
| 95 (×3) | `<SPEAK>(13)あたりですわ。` | That's right. | draft line |
| 105 (×3) | `<SPEAK>(15)センスないですわ・・・。` | You have no taste... | draft line |
| 217 | `「判定」段階` | "judging" stage |  |
| 220 | `<FLAGOFF>(90)楽器の演奏をやめるフラグ解除` | clear the stop-playing flag |  |
| 221 | `FLAGOFF>(88)ピアニスト出現フラグの解除` | (FLAGOFF) clear the pianist-appears flag |  |
| 225 | `はずれ` | wrong | case label |
| 228 | `<SPEAK>(16)せっかくこころをこめてひいたのに・・・` | And I played it with all my heart... | draft line |
| 231 | `<SPEAK>(17)でなおしといで！` | Come back when you're ready! | draft line |
| 234 | `<BGM>(7)鼻歌` | humming | BGM label: Luigi's humming tune; also in event04, event12, event15, event29, event32, event33, event44, event46, event49, event54, event63, event70, event87, event91, event93 |
| 239 | `正解` | correct | case label |
| 242 | `<SPEAK>(20)・・・すごいのね。` | ...You're quite something. | draft line |
| 245 | `<SPEAK>(21)ほしくなったわ・・・あなたのタマシイが！！` | Now I want it... your SOUL!! | draft line |
| 252 | `<BGM>(23)専用バトルＢＧＭ` | dedicated battle BGM |  |
| 255 | `終了処理` | end processing | section header; also in event72 |
| 260 | `<FLAGON>(89)ピアニストデモを見た` | saw the pianist demo |  |

### event04

`Event/event04.szp:event04/text/event04.txt`: 20 Japanese lines; eventinfo: map2. Toad (4); the draft lines mention Mario's five lost items and a ghost called Miēru.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `キノピオ(4)` | Toad (4) | header |
| 23 | `停電電話を経験したことがある` | has been through the blackout phone call |  |
| 35 | `<SPEAK>(21)停電後` | after the blackout | case/line label |
| 48 | `マリオの絵を一度でも見た終了判定` | end check: has seen Mario's painting at least once |  |
| 54–151 | `初期会話終了判定` … `<FLAGON>(54)初期会話終了判定` | end check: first conversation | 2 lines |
| 69 | `<SPEAK>(13)しってますか？` | Do you know? | draft line |
| 90 | `<SPEAK>(17)ひとの　おとしものから　れいかんを　えて` | ...gets a psychic sense from people's lost things | draft line, first words only |
| 92 | `<SPEAK>(18)その　ミエールという　オバケなら` | That ghost called Miēru... | draft line; Miēru ("can see") **(?)** is the fortune-teller |
| 95 | `<SPEAK>(19)マリオさんの　おとしものを` | Mario's lost things... | draft line, first words only |
| 98 | `<SPEAK>(20)オバケたちの　はなしを　ぬすみぎき` | eavesdropping on the ghosts' talk | draft line, first words only |
| 108 | `見てしまったのですねキノピオ` | "So you've seen it" Toad | section header |
| 120 | `<SPEAK>(2)みてしまったのですね・・・` | So you've seen it... | draft line |
| 124 | `<SPEAK>(3)わたくしも　あれを　みたときは` | When I saw that too... | draft line |
| 126 | `<SPEAK>(4)ところで　にげるとちゅう　ちら、と` | By the way, while running away I caught a glimpse... | draft line |
| 128 | `<SPEAK>(5)ぼうし、てぶくろ、ドタぐつ、てがみ、スター` | hat, gloves, clodhoppers, letter, star | draft line: Mario's five items |
| 131 | `<SPEAK>(6)ああ、どこに　あったか　おもいだせれば` | Ah, if only I could remember where they were | draft line |
| 169 | `泣きキノピオ` | crying Toad | section header |
| 183 | `<SPEAK>(0)井戸の底に恐ろしいものが・・・！` | Something terrible at the bottom of the well...! | draft line |

### event07

`Event/event07.szp:event07/text/event07.txt`: 10 Japanese lines; eventinfo: map2. Key demo: a ghost vanishes and a key appears.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `カギデモ` | key demo | header |
| 22 | `//影を消す` | // remove shadows |  |
| 35 | `//カメラパス` | // camera path |  |
| 39 | `//じゅうたん` | // carpet |  |
| 52 | `おばけウェイト(合計720フレーム)` | ghost wait (720 frames in all) |  |
| 56 | `<ACTOR>"demo_key"<SE>(0)//カギの音` | // key sound |  |
| 90 | `//爆発` | // explosion |  |
| 101 | `//イベント終了（おばけ消滅、カギ出現）` | // end of event (ghost vanishes, key appears) |  |
| 112 | `//見えない所に強制ワープ。` | // forced warp to somewhere out of sight. |  |

### event08

`Event/event08.szp:event08/text/event08.txt`: 34 Japanese lines; eventinfo: map1. The Professor's lab, with the hub menu (practice, gallery, mansion, hidden mansion).

| Line | Japanese | English | Note |
|---|---|---|---|
| 12 | `テレサの解放をしたか判定` | check: have the Boos been released? | also in event26 |
| 15 | `説明終えたか判定` | check: explanation finished? | also in event26 |
| 20 | `<SPEAK>(21)まっとったぞ。ルイージくん！` | I've been waiting for you, Luigi! | draft line; also in event26 |
| 65 | `<FLAGON>(75)説明を終えた判定` | check: explanation finished | flag comment; also in event26 |
| 66 | `<FLAGON>(35)常駐執事の配置フラグ` | flag that places the resident butler | also in event26, event27 |
| 68 | `*デフォルトと同じ` | *same as default | also in event26 |
| 70 (×2) | `<SPEAK>(0)何のようじゃ、ルイージくん？` | What do you need, Luigi? | draft line; also in event26 |
| 79 (×2) | `裏屋敷？` | hidden mansion? | 裏屋敷 "back mansion", the second-quest mansion |
| 95 | `初期地下ラボか、デフォルトかを判別` | check: first basement-lab visit, or default? | also in event26 |
| 99 | `初期地下ラボ` | first basement-lab visit | section header |
| 102 | `<FLAGON>(7)初期地下ラボを終えた判定` | check: first basement-lab visit done | also in event26, event28 |
| 104 (×2) | `//おしゃべりカメラ` | // talking camera | also in event26 |
| 107 | `<SPEAK>(13)・・・そうか、そうか。` | ...I see, I see. | draft line; also in event26 |
| 112 | `<SPEAK>(14)ン？　そんなことより` | Hm? Never mind that... | draft line, first words only; also in event26 |
| 117 | `<SPEAK>(15)ここはな・・・・・・` | This place...... | draft line, first words only; also in event26 |
| 121 | `<SPEAK>(16)わしが　にちや` | I, day and night... | draft line, first words only; also in event26 |
| 135 | `<SPEAK>(32)しかし　オバケけんきゅうを　せんもんにする` | But as someone who specialises in ghost research... | draft line, first words only; also in event26 |
| 139 | `<SPEAK>(33)そういえば　さきに　キミそっくりで` | Come to think of it, earlier someone just like you... | draft line, first words only; also in event26 |
| 146 | `<SPEAK>(34)え・・・・・・？` | Eh......? | draft line; also in event26 |
| 150 | `<SPEAK>(35)それは　キミの　にいさんじゃと？` | That was your older brother, you say? | draft line; also in event26 |
| 155 | `<SPEAK>(36)オバケと` | Ghosts... | draft line, first word only; also in event26 |
| 160 | `<SPEAK>(37)・・・わかった、ここは` | ...All right, here... | draft line, first words only; also in event26 |
| 201 | `練習` | practice | menu case; also in event26 |
| 208 | `<FLAGON>(6)デフォルトトレーニングイベント起動のためのフラグ` | flag for starting the default training event | also in event26 |
| 215 | `屋敷に行く` | go to the mansion | menu case; also in event26 |
| 219 | `<SPEAK>(6)気をつけてな、ルイージくん！` | Take care, Luigi! | draft line; also in event26 |
| 225 (×2) | `専用タグ（デモ〜ワープ〜ワイプ）` | dedicated tag (demo → warp → wipe) | also in event26 |
| 230 | `ギャラリーに行く` | go to the gallery | menu case; also in event26 |
| 243 | `裏屋敷に行く` | go to the hidden mansion | menu case; also in event26 |

### event09

`Event/event09.szp:event09/text/event09.txt`: 150 Japanese lines; eventinfo: map3. First training session with the Professor (vacuum tutorial, scored by ghosts caught).

| Line | Japanese | English | Note |
|---|---|---|---|
| 22 | `<SPEAK>(46)しんでしまうとはなにごとじゃ！` | What do you mean by dying on me! | draft line |
| 26 | `<FLAGOFF>(58)博士を怒らすフラグ` | flag that angers the Professor | also in event10 |
| 46 | `//　　　　　　はじめてのトレーニング開始` | // first training: start |  |
| 51 | `<SPEAK>(34)その掃除機は、わしの発明したオバケバキューム！` | That vacuum is my invention, the Ghost Vacuum! | draft line |
| 54 | `<SPEAK>(35)いろんなものを吸いこむことができるぞ。とりあえず、やってみい。` | It can suck up all sorts of things. Go on, give it a try. | draft line |
| 69 | `<SPEAK>(36)いくら　キミの　にいさんの` | No matter how much your brother... | draft line, first words only |
| 72 | `<SPEAK>(37)Ｒのおしこみぐあいで、吸いこむつよさもかわるぞ。` | How far you press R changes how hard it sucks. | draft line |
| 75 | `<SPEAK>(38)あんまり、吸いこみ続けてるとオーバーヒートするがの。ちゅういしてな♪` | Keep sucking too long and it overheats. Be careful ♪ | draft line |
| 78 | `<SPEAK>(39)よ〜し、そろそろトレーニングをはじめるとするか` | Right~, time to start the training | draft line |
| 84 | `//　　　　　　以下デフォルトと全く同じ` | // everything below is exactly the same as default |  |
| 89 | `<SPEAK>(0)わしのペットのオバケたちがれんしゅうあいてじゃ。` | My pet ghosts will be your practice partners. | draft line; also in event10 |
| 92 | `<SPEAK>(1)ちかくによってきたらメインの３Ｄスティックで、ライトをあててみい。` | When they come close, shine the light on them with the main 3D Stick. | draft line; also in event10 |
| 95 | `<SPEAK>(2)さ〜て、なにがおこるじゃろうな〜？` | No~w, what will happen~? | draft line; also in event10 |
| 98 | `<SPEAK>(3)・・・練習かいし！` | ...Practice, begin! | draft line; also in event10 |
| 109–450 | `//　　　　　　　　　　1回目` … `//　　　　　　　　　　6回目` | // round N | section header, one per round; 6 lines; also in event10 |
| 111 (×3) | `//移行` | // transition | also in event10 |
| 113–120 | `<FLAGON>(189)特殊死に方に飛ばすフラグ` … `<FLAGOFF>(189)特殊死に方に飛ばすフラグ` | flag that sends (Luigi) to the special-death branch | 2 lines; also in event10 |
| 114–121 | `<FLAGON>(58)博士を怒らせるフラグ` … `<FLAGOFF>(58)博士を怒らせるフラグ` | flag that makes the Professor angry | 2 lines; also in event10 |
| 128 | `<SPEAK>(4)オバケはくらいところが、だ〜いすき。` | Ghosts lo~ve dark places. | draft line; also in event10 |
| 131 | `<SPEAK>(5)きゅうに光をあてると、うごけなくなってしまう。` | Shine light on them suddenly and they freeze. | draft line; also in event10 |
| 155 | `<SPEAK>(28)びっくりどっきりさせてＲで吸いこむんじゃよ。` | Give them a fright and suck them up with R. | draft line; also in event10 |
| 158 (×5) | `<SPEAK>(32)なかなか吸いこめない時は、Ｃスティックをオバケと、はんたいのむきにたおすんじゃ。` | If you can't suck one in, tilt the C Stick away from the ghost. | draft line; also in event10 |
| 187 | `<SPEAK>(9)ほほお・・・。` | Oho... | draft line; also in event10 |
| 196–454 | `//4回目に飛ばす` … `//7回目に飛ばす` | // jump to round N | one line per round; 4 lines; also in event10 |
| 249 (×2) | `<SPEAK>(8)それ、おつぎはこっちじゃ。` | There, next one's over here. | draft line; also in event10 |
| 268 | `<SPEAK>(29)オバケはくらいところがだいすきなんじゃよ。・・・か〜わいいの〜！` | Ghosts just love dark places... how cu~te! | draft line; also in event10 |
| 308 | `<SPEAK>(10)まだまだ。気をぬくな、ルイージくん` | Not yet. Don't let your guard down, Luigi | draft line; also in event10 |
| 339 (×3) | `<SPEAK>(30)ホ〜レ。くるぞ、くるぞ〜。` | He~re. Here they come, here they come~. | draft line; also in event10 |
| 358 (×3) | `<SPEAK>(11)ふむふむ・・・。` | Mm-hm... | draft line; also in event10 |
| 457 | `//　　　　　　　　　　終了` | // end | section header; also in event10 |
| 468 | `<SPEAK>(13)スト〜ップ！はい、そこまで〜！！` | Sto~p! All right, that's it~!! | draft line; also in event10 |
| 471 | `<SPEAK>(14)どれどれ、こんかいの結果は・・・。` | Let's see, this time's result... | draft line; also in event10 |
| 480 | `//判定まち` | // waiting for the result | also in event10 |
| 488 | `//　　　　　　　　　数の判定(入れ子)` | // count check (nested) | also in event10 |
| 494–1131 | `1匹より少ない` … `//12匹より少ない` | // fewer than N | one line per count, 1-12; 12 lines; also in event10 |
| 497 | `<SPEAK>(15)あららら、あららら。つかまえられなかったか・・・。` | Oh dear, oh dear. Didn't catch any... | draft line; also in event10 |
| 548–1185 | `//1匹以上` … `//11匹以上` | // N or more | one line per count, 1-11; 11 lines; also in event10 |
| 557 | `<SPEAK>(16)1ぴきか・・・。せつないの。` | One, eh... How sad. | draft line; also in event10 |
| 615–674 | `<SPEAK>(17)2ひきか、少ないの。` … `<SPEAK>(18)3ひきか、少ないの。` | N, eh. Not many. | draft lines for 2 and 3; 2 lines; also in event10 |
| 733 | `<SPEAK>(19)4ひきか。まあまあじゃな。` | 4, eh. Not bad. | draft line; also in event10 |
| 790 | `<SPEAK>(20)5ひきか。なかなかやるの〜。` | 5, eh. Pretty good~. | draft line; also in event10 |
| 847–1135 | `<SPEAK>(21)6ひきか！すごいなルイージくん！！` … `<SPEAK>(26)11ひきか！すごいなルイージくん！！` | N! Amazing, Luigi!! | draft lines for 6-11; 6 lines; also in event10 |
| 962 (×5) | `<SPEAK>(31)きょうのうんせいは、だいきちじゃ！` | Today's fortune: excellent luck! | draft line; also in event10 |
| 1189 | `<SPEAK>(27)12ひきいじょうか〜！！！` | 12 or more~!!! | draft line; also in event10 |

### event10

`Event/event10.szp:event10/text/event10.txt`: 143 Japanese lines; eventinfo: map3. Repeat training session. Nearly identical to event09.

| Line | Japanese | English | Note |
|---|---|---|---|
| 21 | `<SPEAK>(34)しんでしまうとはなにごとじゃ！` | What do you mean by dying on me! | draft line |
| 51 | `//　　　　　　　　　　開始` | start | section header |

### event11

`Event/event11.szp:event11/text/event11.txt`: 13 Japanese lines; eventinfo: map2. Professor's Game Boy Horror call after a boss; the branches depend on which boss was beaten.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `開始処理` | start-up processing | section header; also in event16, event42, event50, event73, event74, event80, event85, event88, event96 |
| 12 | `<BGM>(34)着メロ` | ringtone | BGM label; also in event42, event80, event88 |
| 30 | `<BGM>(35)通信会話` | transmission conversation | BGM label for the Game Boy Horror call; also in event29, event42, event44, event80 |
| 34 | `分岐：微妙に会話の内容が変わります` | Branch: the conversation changes slightly | also in event42, event80 |
| 35 | `ボスクッパテレサを倒した跡の会話はCHECKFLAG(82)の前に入ることになると思います。（中嶋）` | I think the conversation after beating the Bowser-Boo boss will go before CHECKFLAG(82). (Nakajima) | 跡 is a slip for 後 "after"; also in event42, event80 |
| 39 | `<CASE>"82on" ジャンボテレサを倒した後` | after beating the Jumbo Boo | also in event42, event80 |
| 76 (×3) | `LUIGIFREE>この後もデモ（研究所）なのでこれは実行されなくてもよし（中嶋）` | (LUIGIFREE) Another demo (the lab) follows, so it's fine if this doesn't run (Nakajima) | note on a disabled tag; also in event42, event80 |
| 82 | `<CASE>"68on" 影ボスを倒した後` | after beating the shadow boss | also in event42, event80 |
| 125 | `<CASE>"39on" 赤ちゃんボスを倒した後` | after beating the baby boss | also in event42, event80 |
| 165 | `<CASE>"39off"!!!!!!!!!!!!!!ここに飛ぶことはありえないはずですが、，万が一飛んだときは` | !!!! It should be impossible to jump here, but if it ever does, | also in event42, event80 |
| 166 | `長くWAITして知らせます。` | it signals that with a long WAIT. | continues the line above; also in event42, event80 |

### event12

`Event/event12.szp:event12/text/event12.txt`: 3 Japanese lines; eventinfo: map2. Element obtained (an elemental medal (?)).

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `エレメントゲット` | element get | section header: elemental medal obtained **(?)**; also in event54, event70 |
| 50 | `<FLAGON>(86)再生終了` | playback finished | flag comment; also in event15, event44, event54, event70, event91 |

### event13

`Event/event13.szp:event13/text/event13.txt`: 2 Japanese lines; eventinfo: map2. Hide-and-seek start call.

| Line | Japanese | English | Note |
|---|---|---|---|
| 4 | `<SPEAK>(0)も〜〜〜〜〜〜〜〜いいよ！` | Rea~~~~~dy! | draft line: the hide-and-seek "come and find me" call |
| 7 | `<FLAGON>(65)かくれんぼの起動判定` | hide-and-seek start check |  |

### event15

`Event/event15.szp:event15/text/event15.txt`: 4 Japanese lines; eventinfo: map2. Professor's Game Boy Horror call.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `博士GB通信` | Professor's GB transmission | header: call on the Game Boy Horror |

### event16

`Event/event16.szp:event16/text/event16.txt`: 3 Japanese lines; eventinfo: map2. Boo count check.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `テレサチェック　イベント１６` | Boo check, event 16 | header |
| 7 | `<CHECKTELESA>(19)(29)(34)(38)(39)前の値より大きく、後ろの値以下の場所に飛びます。` | (CHECKTELESA) jumps to the case greater than the previous value and at most the next one. | explains the tag |

### event17

`Event/event17.szp:event17/text/event17.txt`: 9 Japanese lines; eventinfo: map2. Toad (1).

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `// キノピオ(1)` | Toad (1) | header |
| 6 | `キノピオに話したか判別` | check: talked to Toad? | also in event32, event63 |
| 11 | `停電を経験したことがある` | has been through the blackout |  |
| 24 | `<SPEAK>(15)停電後` | after the blackout | case/line label |
| 34 | `テレサ解放？` | Boos released? | also in event47 |
| 47 | `<SPEAK>(14)テレサが・・・` | The Boos... | draft line |
| 137 | `<SPEAK>(7)気分明快` | mood: cheerful **(?)** | draft line; perhaps a slip for 気分爽快 "feeling refreshed" |

### event22

`Event/event22.szp:event22/text/event22.txt`: 5 Japanese lines; eventinfo: map2. Shutter flag and battle BGM.

| Line | Japanese | English | Note |
|---|---|---|---|
| 20 | `<FLAGON>(91)シャッター` | shutter | flag comment |
| 27 | `<HLIGHTOFF>ライト` | (HLIGHTOFF) light |  |
| 29 | `<WAIT>(10)待ち` | wait |  |
| 31 | `<BGM>(32)バトルＢＧＭ` | battle BGM | also in event33, event36, event37, event49, event82, event89 |

### event23

`Event/event23.szp:event23/text/event23.txt`: 1 Japanese lines; eventinfo: map2. Run-once script.

| Line | Japanese | English | Note |
|---|---|---|---|
| 9 | `<FLAGON>(89)スクリプトが1回起動したフラグ` | flag: script has run once |  |

### event24

`Event/event24.szp:event24/text/event24.txt`: 12 Japanese lines; eventinfo: map2. The twins ask Luigi to play hide-and-seek.

| Line | Japanese | English | Note |
|---|---|---|---|
| 31 | `出現モーション` | appearance motion |  |
| 35 | `<SE>(93)謎解き正解音` | puzzle-solved sound | SE label; also in event34, event35, event37, event49, event68, event84, event89 |
| 39 | `<SPEAK>(8)・・・たのしい？` | ...Having fun? | draft line, twins |
| 43 | `<SPEAK>(0)おひげのおじちゃん！　いっしょに、かくれんぼしようよ〜〜！` | Mister Mustache! Let's play hide-and-seek together~~! | draft line, twins |
| 45 | `<SPEAK>(1)いいでしョ、いいでしョ〜〜！？` | Can we, can we~~!? | draft line |
| 51 | `<SPEAK>(4)わ〜〜〜〜〜〜い！` | Yaa~~~~~y! | draft line |
| 54 | `<SPEAK>(5)じゃ、かくれるよ。へやのそとでまっててネ！` | OK, we're hiding. Wait outside the room! | draft line |
| 56 | `<FLAGON>(170)かくれんぼ実行中フラグ` | flag: hide-and-seek in progress |  |
| 57 | `<FLAGON>(37)ふたごメッセージ処理フラグ` | flag for twins message handling |  |
| 66 | `<SPEAK>(6)い〜〜〜〜〜〜〜〜〜だ！！` | Nyaa~~~~~h!! | draft line: a childish "no way" |

### event25

`Event/event25.szp:event25/text/event25.txt`: 1 Japanese lines; eventinfo: map2. Treasure placement.

| Line | Japanese | English | Note |
|---|---|---|---|
| 3 | `<FLAGON>(38)宝配置` | treasure placement | flag comment |

### event26

`Event/event26.szp:event26/text/event26.txt`: 40 Japanese lines; eventinfo: none (not loaded, see above). Debug copy of the lab script. See the event26 section above.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `デバグ用` | for debugging | first line of the file, before four FLAGONs |
| 32 | `<SPEAK>(22)どうやらキミのにいさんは` | It seems your brother... | draft line, first words only |
| 35 | `<SPEAK>(23)で、さっそく　しらべて　みたところ・・・` | So I looked into it right away... | draft line |
| 38 | `<SPEAK>(24)おおぜいの` | A great many... | draft line, first word only |
| 41 | `<SPEAK>(25)にいさんを` | Your brother... | draft line, first word only |
| 46 | `<SPEAK>(26)じゃが　テレサは` | But the Boos... | draft line, first words only |
| 48 | `<SPEAK>(27)フェッ、フェッ、フェッ！` | Heh, heh, heh! | draft line |
| 51 | `<SPEAK>(28)こんなことも　あろうかと` | Expecting something like this... | draft line, first words only |
| 90 | `//初期地下ラボ` | first basement-lab visit | section header |
| 165 | `// デフォルト` | default | section header |

### event27

`Event/event27.szp:event27/text/event27.txt`: 2 Japanese lines; eventinfo: map2. Butler placement.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `執事配置イベント（ロード1回）` | butler placement event (load once) | header |

### event28

`Event/event28.szp:event28/text/event28.txt`: 7 Japanese lines; eventinfo: map6. Gallery.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `ギャラリー` | gallery | header |
| 15 | `チェック` | check |  |
| 18 | `初めてか、そうでないか` | first time or not |  |
| 21 | `初めて` | first time | case label |
| 53 | `<SPEAK>(0)なんのようじゃ、ルイージくん？` | What do you need, Luigi? | draft line |

### event29

`Event/event29.szp:event29/text/event29.txt`: 24 Japanese lines; eventinfo: map2. Professor's call after Boos are caught.

| Line | Japanese | English | Note |
|---|---|---|---|
| 3 | `// 博士GB通信` | Professor's GB transmission | header: call on the Game Boy Horror |
| 32 | `テレサ１匹ゲット` | got 1 Boo | case label |
| 46 | `テレサ５匹ゲット` | got 5 Boos | case label |
| 96–186 | `<SPEAK>(5)よくぞ、わしのかわいいテレサをつかまえてくれた！` … `<SPEAK>(25)よくぞ、わしのかわいいテレサをつかまえてくれた！` | Well done catching my darling Boos! | the same placeholder after 16 SPEAK tags; 16 lines |
| 192 | `08/17　追加` | 08/17 added | dated note |
| 236 | `<SPEAK>(4)きをつけてな、ルイージくん！` | Take care, Luigi! | draft line |

### event30

`Event/event30.szp:event30/text/event30.txt`: 3 Japanese lines; eventinfo: map2. Elevator up to the roof.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント３０` | event 30 | header |
| 3 | `「エレベータ登り」` | "Elevator up" |  |
| 5 | `カラクリ部屋でエレベータに乗ると、屋上へ` | Taking the elevator in the clockwork room brings you to the roof |  |

### event32

`Event/event32.szp:event32/text/event32.txt`: 10 Japanese lines; eventinfo: map2. Toad (2), save point.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `// キノピオ(2)` | Toad (2) | header |
| 28 | `<SPEAK>(0)セーブ(せめてもの　おんがえしに　これを・・・！)` | Save (please take this, as a small token of thanks...!) | draft line |
| 57 | `<SPEAK>(1)エーン・・・エーン・・・` | Waah... waah... | draft line |
| 60 | `<SPEAK>(2)ん？` | Hm? | draft line |
| 63 | `<SPEAK>(3)わああー！` | Waaah! | draft line |
| 70 | `<WAIT>(20)ライト待ち` | wait for the light | also in event63 |
| 72 | `<SPEAK>(4)おねがいです` | Please... | draft line, first word only |

### event33

`Event/event33.szp:event33/text/event33.txt`: 36 Japanese lines; eventinfo: map2. Minigame with a ghost named Tsubōn (?).

| Line | Japanese | English | Note |
|---|---|---|---|
| 3 | `吸い込み判定` | vacuum check | section header |
| 5 | `<CHECKFLAG>(40)"get""no_get"　←ツボーン吸い込みフラグ（４０）` | <- Tsubōn vacuumed flag (40) | ツボーン: a ghost name **(?)** |
| 15 | `導入部` | introduction | section header |
| 22 (×3) | `<FLAGOFF>(113)　←ツボーン引っ込みフラグ（１１３）をクリア` | <- clear the Tsubōn withdraw flag (113) |  |
| 28 | `<CHECKFLAG>(184)"second""first"　←イベント起動回数フラグ（１８４）` | <- event start-count flag (184) |  |
| 74 | `ミニゲーム` | minigame | section header |
| 77 | `<BGM>(31)ミニゲームＢＧＭ` | minigame BGM | also in event38 |
| 79 | `<FLAGON>(117)　←シャッターフラグ（１１７）を立てる` | <- set the shutter flag (117) |  |
| 80 (×3) | `<FLAGON>(113)　←ツボーン引っ込みフラグ（１１３）を立てる` | <- set the Tsubōn withdraw flag (113) |  |
| 83 | `<CAMMODEON>(13)　←ミニゲーム用カメラフラグ（１３）を立てる` | <- set the minigame camera flag (13) |  |
| 90–114 | `■１匹目` … `■７匹目` | ■ ghost no. N | one per ghost, 1-7; 7 lines |
| 119 | `ミニゲーム終了` | minigame end | section header |
| 121 | `<CAMMODEOFF>(13)　←ミニゲーム用カメラフラグ（１３）をクリア` | <- clear the minigame camera flag (13) |  |
| 141 | `<WAIT>(40)　←判定待ち` | <- wait for the result |  |
| 147 | `数の判定` | count check | section header |
| 201 | `ミニゲーム成功` | minigame success | section header |
| 213 | `<FLAGON>(91)　←ポルターガイストフラグ（９１）を立てる` | <- set the poltergeist flag (91) |  |
| 225 | `ミニゲーム失敗` | minigame failure | section header |
| 234 | `ワープ処理` | warp processing | section header |
| 237 | `<FLAGON>(118)　←シャッターフラグ（１１８）を立てる` | <- set the shutter flag (118) |  |
| 238 | `<FLAGON>(113)　←ツボーン引っ込みフラグ（１１３）フラグを立てる` | <- set the Tsubōn withdraw flag (113) |  |
| 243 | `<FLAGON>(184)　←イベント起動回数処理（マップを出たらクリア）` | <- event start count (cleared on leaving the map) |  |

### event36

`Event/event36.szp:event36/text/event36.txt`: 97 Japanese lines; eventinfo: map2. Fortune-teller who reads Mario's lost items.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `新・占い師` | new fortune-teller | header |
| 4 | `開始` | start | section header; also in event38 |
| 8 | `GENONしたか？` | GENON done? |  |
| 20 | `<WAIT>(20)ライトしまいモーションのMAX数` | max. frames of the put-away-flashlight motion | wait comment; also in event85 |
| 30 | `アイテムチェック` | item check |  |
| 46 | `<SPEAK>(0)なにようじゃ？` | What do you want? | draft line |
| 67–303 | `<SPEAK>(6)れいかんが　わかん` … `WINDOW(0)COLOR(9)SPEAK(6)れいかんが　わかん` | My psychic sense isn't stirring **(?)** | draft line; わかん read as 湧かん; 2 lines |
| 73–333 | `<SPEAK>(22)*共通：どんなものでも　よい！　マリオを　たすけたくば、もっと　てがかりに　なるものを　もってくるのじゃ！` … `<SPEAK>(22)どんなものでも　よい！　マリオを　たすけたくば、もっと　てがかりに　なるものを　もってくるのじゃ！` | (*common) Anything will do! If you want to save Mario, bring me more things that can serve as clues! | draft line; 2 lines |
| 82 | `各内容` | each item |  |
| 84 | `帽子` | hat | case label |
| 87 (×5) | `<SPEAK>(8)*共通：ん？　ちょっと　それを　かしてみろ。` | (*common) Hm? Let me borrow that a moment. | draft line |
| 93 (×5) | `<SPEAK>(9)*共通：ううむ・・・・・・こ、これは・・・！` | (*common) Hmm...... Th-this is...! | draft line |
| 95 | `<SPEAK>(10)マリオの「ぼうし」では　ないか。` | Isn't this Mario's "hat"? | draft line |
| 98 (×5) | `初めてならば` | if this is the first time |  |
| 101 (×5) | `<FLAGON>(69)初めての占い判定` | check: first fortune-telling |  |
| 102 (×5) | `<SPEAK>(11)・・・ん？` | ...Hm? | draft line |
| 104 (×5) | `<SPEAK>(12)・・・・・・・・・・・・` | ............ | draft line |
| 106 (×5) | `<SPEAK>(13)そうか・・・マリオは　ぬしの　あにか。` | I see... Mario is your older brother. | draft line |
| 114 | `スター` | star | case label |
| 125 | `<SPEAK>(24)マリオの「スター」では　ないか。` | Isn't this Mario's "star"? | draft line |
| 145 | `メモ` | memo | case label (the letter) |
| 156 | `<SPEAK>(25)マリオの「てがみ」では　ないか。` | Isn't this Mario's "letter"? | draft line |
| 158 | `<SPEAK>(26)「き・ち・ゃ・ダ・メ・だ・！・ル・イ・ー・ジ・！」` | "D-o-n-'-t c-o-m-e, L-u-i-g-i!" | draft line: the letter's text |
| 160 | `<SPEAK>(27)・・・ん？　たった　これだけか？` | ...Hm? Is that all? | draft line |
| 179 | `くつ` | shoes | case label |
| 190 | `<SPEAK>(23)マリオの「ドタくつ」では　ないか。` | Isn't this Mario's "clodhoppers"? | draft line |
| 209 | `グローブ` | glove | case label |
| 220 | `<SPEAK>(28)マリオの「グローブ」では　ないか。` | Isn't this Mario's "glove"? | draft line |
| 239 | `カウンターのインクリメント` | counter increment |  |
| 273 | `カウンター分岐メッセージ` | counter-branch messages |  |
| 276 | `<SPEAK>(14)きませり。` | It has come. | draft line, archaic |
| 279 | `<SPEAK>(15)れいかんが` | My psychic sense... | draft line, first words only |
| 283–297 | `<WAIT>(40)じらす` … `<WAIT>(60)じらす` | keep (the player) in suspense | wait comment; 2 lines |
| 285 | `<SPEAK>(16)すいしょうよ・・・` | O crystal... | draft line |
| 289 | `<SPEAK>(17)うつせ・・・` | Reflect... | draft line |
| 292 | `<SPEAK>(18)ひかれ・・・` | Shine... | draft line |
| 301 | `まだ０こ` | none yet | case label |
| 308 | `１つめ` | 1st (item) | case label |
| 310 | `<SPEAK>(19)おお・・・！` | Oh...! | draft line |
| 314 | `<SPEAK>(20)たすけを　もとめておる・・・` | He is asking for help... | draft line |
| 317 | `<SPEAK>(21)・・・いま　わかるのは　ここまでじゃ。` | ...That's all I can tell for now. | draft line |
| 322 | `２つめ` | 2nd | case label |
| 338 | `３つめ` | 3rd | case label |
| 340 | `<SPEAK>(32)ぬうう・・・きこえてくる・・・` | Nngh... I can hear it... | draft line |
| 344 | `<SPEAK>(33)・・・・・・・・・ぬ？` | ..........Nn? | draft line |
| 347 | `<SPEAK>(34)・・・よく　わからんが` | ...I don't quite understand, but | draft line, first words only |
| 349 | `<SPEAK>(35)うっ！？　これ　いじょうは・・・` | Ugh!? Any more than this... | draft line |
| 354 | `４つめ` | 4th | case label |
| 356 | `<SPEAK>(36)おお・・・・・・きこえるぞ！` | Oh...... I can hear it! | draft line |
| 360 | `<SPEAK>(37)なに・・・・・・・！？` | What.......!? | draft line |
| 363 | `<SPEAK>(38)「はかせに　きを　ゆるすな」。` | "Don't trust the Professor." | draft line: the message from Mario |
| 365 | `<SPEAK>(39)ううむ・・・もうすこし・・・` | Hmm... a little more... | draft line |
| 370 | `ぜんぶそろった！！` | got them all!! | case label |
| 373 | `<SPEAK>(40)おお・・・ちからが　みなぎってくる！` | Oh... power is surging through me! | draft line |
| 375 (×2) | `<SPEAK>(12)・・・・・・・・・` | ......... | draft line |
| 379 | `<SPEAK>(41)こ、これはっ！` | Th-this is...! | draft line |
| 382 | `<SPEAK>(42)クッパ！` | Bowser! | draft line |
| 384 | `<SPEAK>(43)・・・クッパじゃ！` | ...It's Bowser! | draft line |
| 386 | `<SPEAK>(44)ことの　げんきょうは　やはり　クッパか！` | So Bowser is behind all this after all! | draft line |
| 393 | `<SPEAK>(45)どっこい、それは　じぶんで　さがせ。` | Ah, but that you must find out for yourself. | draft line |
| 404 | `お終い` | the end | section header; also in event77, event78 |
| 419 | `キル` | kill |  |
| 427 | `<WAIT>(20)待ち` | wait |  |

### event37

`Event/event37.szp:event37/text/event37.txt`: 9 Japanese lines; eventinfo: map2. Alpha (fade) effect, plus a two-line hint fragment.

| Line | Japanese | English | Note |
|---|---|---|---|
| 14–30 | `<FLAGON>(92)アルファフラグ` … `<FLAGOFF>(92)アルファフラグ` | alpha flag | 2 lines |
| 29 | `どこかで` | Somewhere... | fragment of a hint split by tags **(?)** |
| 31 | `<WAIT>(10)アルファ待ち` | wait for the alpha (fade) |  |
| 32 | `をすると消えるよ。` | ...do (it) and it disappears. | rest of the fragment **(?)** |

### event38

`Event/event38.szp:event38/text/event38.txt`: 15 Japanese lines; eventinfo: map2. Painter ghost.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `画家` | painter | header; also in event78 |
| 10 | `<FLAGON>(92)見えるようになるフラグ` | becomes-visible flag | also in event82 |
| 17 | `実行` | run | section header |
| 25 | `計800フレーム` | 800 frames in all |  |
| 29–36 | `<SPEAK>(0)セリフ１回目` … `<SPEAK>(1)セリフ１回目` | line, 1st time | placeholder; 2 lines |
| 30 | `<SE>(225)朝川君` | Asakawa | SE label: a surname with -kun |
| 38 | `<SPEAK>(2)セリフ２回目` | line, 2nd time | placeholder |
| 41 | `<FLAGON>(177)絵(1)の起動フラグ` | start flag for painting (1) |  |
| 42 | `<FLAGON>(122)シャッターフラグ` | shutter flag |  |
| 47 | `終了` | end | section header |
| 54 | `<FLAGOFF>(92)見えるようになるフラグを落とす` | clear the becomes-visible flag |  |

### event39

`Event/event39.szp:event39/text/event39.txt`: 15 Japanese lines; eventinfo: map2. Diary about "Rosanna".

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `//　本(08/15メッセージの名前のみ正式名称に変更しました)` | // book (08/15: changed only the names in the messages to the official names) | dated note |
| 4 | `//ライトしまう` | // put the flashlight away | also in event56, event57, event58, event59, event60 |
| 9 | `//注目` | // look at (it) | camera focus section; also in event55, event56, event57, event58, event59, event60 |
| 10 | `監視者を置いて注目させる` | place a watcher and make (the camera) look at it |  |
| 16 | `<SPEAK>(0)ふるぼけたぼろぼろのにっきがある。` | There's a battered old diary. | draft line |
| 18 | `<SPEAK>(1)読みますか？` | Read it? | draft line; also in event55, event56, event57, event58, event59, event60 |
| 25 | `<SPEAK>(4)「このあいだの　ロザンナったら　さいこう！」名前が正式に決定したら変えたほうがいいかもしれません。ロザンナとはシャワー豚のことです（中嶋）` | "Rosanna the other day was too much!" + note: may need changing once the name is official; Rosanna is the shower pig (Nakajima) | draft line with a note |
| 27 | `<SPEAK>(5)「れいぞうこの　こおりを` | "Ice from the fridge... | draft line |
| 28 | `たっぷり　いれた　おふろに　とびこむなんて」` | ...jumping into a bath full of it" | continuation |
| 30 | `<SPEAK>(6)「そりゃあ　わたしも　わるかったわ` | "Well, it was my fault too | draft line |
| 31 | `かのじょ　ぶるぶる　ふるえてたもの」` | she was shivering all over" | continuation |
| 33 | `<SPEAK>(7)「でも　ようきな　ロザンナ」名前が正式に決定したら変えたほうがいいかもしれません。ロザンナとはシャワー豚のことです（中嶋）` | "But cheerful Rosanna" + the same name note (Nakajima) | draft line |
| 35 | `<SPEAK>(8)「あつい　シャワーで　もう　じょうきげんよ」` | "is all smiles again after a hot shower" | draft line |
| 37 | `<SPEAK>(9)「ひえた　からだも　そろそろ　ホットね！」` | "her chilled body will soon be hot!" | draft line |

### event40

`Event/event40.szp:event40/text/event40.txt`: 3 Japanese lines; eventinfo: map2. Elevator down from the roof.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント４０` | event 40 | header |
| 3 | `「エレベータ下り」` | "Elevator down" |  |
| 5 | `屋上からエレベータに乗って、カラクリ部屋へ` | From the roof by elevator to the clockwork room |  |

### event44

`Event/event44.szp:event44/text/event44.txt`: 6 Japanese lines; eventinfo: map2. Phone event; notes signed by Takahashi and Nakajima.

| Line | Japanese | English | Note |
|---|---|---|---|
| 46 | `追加しました(高橋)` | Added (Takahashi) | signed note |
| 81 | `<KEYLOCK>(71)71のカギかける---高橋` | (KEYLOCK 71) lock door 71 --- Takahashi | signed note |
| 82 | `<FLAGON>(61)電話起動に使ってるから消さないでね---高橋（自分で間違っていれたものだとばかり思っていました。−−中嶋）` | Used for starting the phone, so don't delete it --- Takahashi (I was sure I had put it in by mistake myself. -- Nakajima) | signed notes |

### event45

`Event/event45.szp:event45/text/event45.txt`: 12 Japanese lines; eventinfo: map2. Lever and phone flags; notes signed by Takahashi.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `ちょっとだけ修正しました---高橋` | Fixed it just a little --- Takahashi | signed note, line 1 |
| 12 (×2) | `<FLAGON>(115)レバーを上げるフラグ。` | flag that raises the lever. |  |
| 13 (×2) | `<WAIT>(50)レバー上げ動作待ち` | wait for the lever-raise motion |  |
| 20 (×2) | `<FLAGON>(10)電話イベント消滅に使用中なので消さないでね---高橋` | In use for removing the phone event, so don't delete it --- Takahashi | signed note |
| 21 (×2) | `<FLAGON>(57)宝箱出現` | treasure chest appears |  |
| 27 | `旧` | old | header of an older copy of the script kept below |
| 28 | `範囲80,Ａボタン起動,3500,-550,-2164` | range 80, starts with the A button, 3500,-550,-2164 | trigger settings |

### event46

`Event/event46.szp:event46/text/event46.txt`: 4 Japanese lines; eventinfo: map2. Enemies appear.

| Line | Japanese | English | Note |
|---|---|---|---|
| 26 | `カメラのフレーム数は640。` | The camera has 640 frames. |  |
| 70 | `<FLAGON>(53)終了判定` | end check | flag comment |
| 71 | `<FLAGON>(91)敵出現` | enemies appear |  |

### event47

`Event/event47.szp:event47/text/event47.txt`: 2 Japanese lines; eventinfo: map2. Knock.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `<SE>(91)ノック` | knock | SE label |

### event49

`Event/event49.szp:event49/text/event49.txt`: 9 Japanese lines; eventinfo: map2. The twins are found.

| Line | Japanese | English | Note |
|---|---|---|---|
| 3 | `<FLAGON>(197)ふたごバグ対策フラグ` | twins bug-workaround flag |  |
| 41 | `<SE>(94)謎解き不正解音` | puzzle-wrong sound | SE label |
| 42 | `<SPEAK>(0)や〜い、ベロベロバ〜！！` | Nyah nyah, neener neener!! | draft line, twins |
| 61 | `<SPEAK>(1)むっ、おじさん、やるね！` | Hmph, mister, you're good! | draft line |
| 80 | `<SPEAK>(2)よくも、みやぶったね！` | How dare you see through us! | draft line |

### event50

`Event/event50.szp:event50/text/event50.txt`: 6 Japanese lines; eventinfo: map2. Baby ghost white-out.

| Line | Japanese | English | Note |
|---|---|---|---|
| 19 | `赤ちゃん` | baby | header |
| 47 | `ホワイトアウト` | white-out |  |
| 48 | `<WAIT>(16)ホワイトアウトの具合によってここを調整しないと消えるポーズが変なところで途切れる（中嶋）` | Unless this is tuned to the white-out, the vanishing pose gets cut off at an odd point (Nakajima) | signed note |
| 49 | `<NORMALSCREEN>次もデモなのでこれ以降は実行されなくてもいいでしょう。` | (NORMALSCREEN) Another demo follows, so it should be fine if the rest doesn't run. |  |

### event52

`Event/event52.szp:event52/text/event52.txt`: 4 Japanese lines; eventinfo: map12. Demo in which Mario pops out.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `デモの準備` | demo preparation |  |
| 5 | `<BGM>(27)冒頭` | opening | BGM label |
| 33 | `<BGM>(28)マリオ飛び出す` | Mario pops out | BGM label |
| 63 | `<BGM>(29)マリオへカメラ落ち着いたら` | once the camera has settled on Mario | BGM label |

### event53

`Event/event53.szp:event53/text/event53.txt`: 7 Japanese lines; eventinfo: map2. Boo message event. The comments document the COUNTJMP2 tag.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `テレサメッセージイベント` | Boo message event | header |
| 3 | `COUNTJMP2はインデクスが0なら今までのCOUNTJMPと同じ使い方。` | With index 0, COUNTJMP2 works like the old COUNTJMP. | tag documentation; also in event77 |
| 4 | `COUNTJMP2(0)でテレサの種類を判別し、` | COUNTJMP2(0) tells which Boo it is, and |  |
| 5 | `COUNTJMP2(1)でテレサのメッセージを切り替えます。` | COUNTJMP2(1) switches the Boo's message. |  |
| 7 | `カウンターは佐藤君がセットしてくれるので` | Sato sets the counter for us, so |  |
| 8 | `このイベントでCLEARCOUNTタグを使ってはいけません。` | don't use the CLEARCOUNT tag in this event. | also in event77 |
| 11 | `テレサの種類の判別` | identify the kind of Boo |  |

### event55

`Event/event55.szp:event55/text/event55.txt`: 5 Japanese lines; eventinfo: map2. Book.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `// 　　本` | book | section header; also in event56, event57, event58, event59, event60 |
| 15 | `<SPEAK>(0)本がある。` | There's a book. | draft line; also in event57, event58, event59, event60 |

### event56

`Event/event56.szp:event56/text/event56.txt`: 11 Japanese lines; eventinfo: map2. Book: Father's Child-Rearing Diary.

| Line | Japanese | English | Note |
|---|---|---|---|
| 18 | `<SPEAK>(0)ちちの　こそだて　にっき」がある。` | There's "Father's Child-Rearing Diary". | draft line |
| 27 | `<SPEAK>(4)「きょう　おもしろいことが　わかった。」` | "Found out something interesting today." | draft line |
| 29 | `<SPEAK>(5)「わが　いとしの　むすこたちは　なんと！」` | "My beloved sons, believe it or not!" | draft line |
| 31 | `<SPEAK>(6)「ひと　みずと　こおりが　きらいなのだ」` | "(they) hate water and ice" | draft line; ひと read as a stray word **(?)** |
| 33 | `<SPEAK>(7)「ちかづけると　がたがた　ふるえてしまう」` | "bring it near and they shake and shiver" | draft line |
| 35 | `<SPEAK>(8)「すききらいは　いかんな」` | "Being picky won't do." | draft line |

### event61

`Event/event61.szp:event61/text/event61.txt`: 20 Japanese lines; eventinfo: map2. Paintings that startle Luigi once all the candles are lit.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント６１` | event 61 | header |
| 3 | `「絵に驚かされるデモ」` | "Demo where (Luigi) is startled by the paintings" |  |
| 5 | `部屋のろうそくの火が全て点灯したらイベント開始` | The event starts when all the candles in the room are lit |  |
| 9 | `イベントフラグ[14]がＯＮになれば開始。` | Starts when event flag [14] turns ON. |  |
| 11 (×2) | `<SE>(89)笑い声` | laughter | SE label; also in event94 |
| 22 | `カメラとライトの再生` | camera and light playback |  |
| 31 | `メッセージ表示処理` | message display |  |
| 38–107 | `<SPEAK>(0)正面の絵` … `<SPEAK>(7)正面の絵` | front painting | placeholder; 3 lines |
| 48 | `<SPEAK>(1)１枚目の絵` | 1st painting | placeholder |
| 60 | `<SPEAK>(2)２枚目の絵` | 2nd painting | placeholder |
| 71 | `<SPEAK>(3)３枚目の絵` | 3rd painting | placeholder |
| 82 | `<SPEAK>(4)４枚目の絵` | 4th painting | placeholder |
| 92 | `<SPEAK>(5)おばけのざわめき` | the ghosts' murmuring | placeholder |
| 125 | `<FLAGON>(91)オバケ出現` | ghost appears | flag comment |

### event63

`Event/event63.szp:event63/text/event63.txt`: 7 Japanese lines; eventinfo: map2. Toad (3), save point.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `// キノピオ(3)` | Toad (3) | header |
| 28 | `<SPEAK>(0)セーブ` | Save | placeholder |
| 57 | `<SPEAK>(1)えぐっ・・・えぐっ・・・ひっく` | *sob*... *sob*... *hic* | draft line |

### event64

`Event/event64.szp:event64/text/event64.txt`: 11 Japanese lines; eventinfo: map10. Baby boss intro.

| Line | Japanese | English | Note |
|---|---|---|---|
| 16 | `<MENUOFF>なぜかこれを使うと赤ん坊にもやがかかる（7/28現段階ではうまくいっています）` | (MENUOFF) For some reason using this puts a haze over the baby too (as of 7/28 it works) | dated note |
| 22 | `ACTOR>"dbaby"COLOFF>赤ちゃんが消えたり、よく分からない副作用を起こすことがある（中嶋）` | (COLOFF on "dbaby") can make the baby vanish or cause other side effects we don't understand (Nakajima) | note on a disabled tag |
| 27 | `<ACTOR>"dbaby"<ACT>"DM_DEMOWAIT"見えない場所で待ってる` | waits out of sight |  |
| 28 | `<ACTOR>"demo_luigi"<ACT>"WAIT0"きょろきょろ` | looks around |  |
| 41 | `<ACTOR>"dbaby"<PATH>"demo2"ぐぐーっっとせりあがってくる` | rises up with a whoosh |  |
| 95 | `<SE>(86)泣き声` | crying | SE label |
| 105 | `<ACTOR>"dbaby"<ACT>"DM_SYUTUGEN"出現` | appears |  |
| 110 | `<ACTOR>"demo_luigi"<POS>(350)(0)(-600)ルイージが見える場所に移動` | move to where Luigi can see |  |
| 116 | `<ACTOR>"dbaby"<ACT>"KOGEKI"バトル開始の合図となる動き` | the motion that signals the start of the battle |  |
| 123 | `<GENON>"dbaby"ボス赤ちゃんの思考ルーチン起動` | start the boss baby's AI routine |  |
| 143 | `<CANCEL>このタグは新製品です。消さないでね（内容・・・イベントの解放時にシャドウのリセットをしない）` | (CANCEL) This tag is a new product. Don't delete it (what it does: no shadow reset when the event is released) |  |

### event65

`Event/event65.szp:event65/text/event65.txt`: 9 Japanese lines; eventinfo: map2. Warp to the shadow boss.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント６５` | event 65 | header |
| 3 | `「影ボスマップへのワープ」` | "Warp to the shadow boss map" |  |
| 5 | `墓地でスカル３匹を倒した後、墓石の前のスポットに侵入するとイベント開始` | After beating the 3 skulls in the graveyard, entering the spot in front of the gravestone starts the event |  |
| 12 | `<CHECKFLAG>(59)"59on""59off"　墓に注目した後のイベント` | event after looking at the grave |  |
| 14 | `<CHECKFLAG>(74)"74on""74off"　スカル３匹を倒したフラグ` | flag: 3 skulls defeated |  |
| 47 | `<HLIGHTON>ライトしまう` | (HLIGHTON) put the light away |  |
| 48 | `<WAIT>(23)しまい待ち` | wait for the put-away |  |
| 68 | `サウンド分の余白データ` | padding for the sound |  |
| 109 | `<SE>(221)朝川君` | Asakawa | SE label: a surname with -kun |

### event66

`Event/event66.szp:event66/text/event66.txt`: 32 Japanese lines; eventinfo: map13. Shadow boss intro, with detailed timing notes.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント６６` | event 66 | header |
| 3 | `「影ボスと戦う前のイベント」` | "Event before fighting the shadow boss" |  |
| 5 | `イベント６５からワープしてくる` | warps in from event 65 |  |
| 6 | `墓地でスカル３匹を倒した後、墓石の前のスポットに侵入するとイベント６６にワープ` | After beating the 3 skulls in the graveyard, entering the spot in front of the gravestone warps to event 66 |  |
| 25 | `カメラ再生開始` | start camera playback | also in event75 |
| 29 | `<WAIT>(20)フェードインの長さによって調節する部分` | part to tune to the length of the fade-in |  |
| 46 | `ここまで調整してはダメ！！` | Don't tune up to here!! |  |
| 47 | `236フレーム` | 236 frames |  |
| 49 | `この部分は極力調整しないこと！！` | Avoid tuning this part as far as possible!! |  |
| 53 | `本体思考ルーチンセット` | set the main body's AI routine |  |
| 61 | `本体出現` | main body appears |  |
| 70 | `<WAIT>(5) 　　------------------(A)と合わせて、３２フレーム` | ------ 32 frames together with (A) | (A) marks the WAIT(27) a few lines earlier |
| 79 | `閃光ありのカミナリが鳴る` | thunder with a lightning flash |  |
| 88 (×2) | `ここまでは極力調整しないこと！！` | Avoid tuning up to here as far as possible!! |  |
| 90 | `ここは調整しなければならない部分！！(BOSS_FIRE_WAIT_TIME)` | This is the part that must be tuned!! (BOSS_FIRE_WAIT_TIME) |  |
| 91 | `(BOSS_FIRE_WAIT_TIMEが19〜58までならここだけで調節可)` | (if BOSS_FIRE_WAIT_TIME is 19-58, tuning here alone is enough) |  |
| 92 | `(19以下なら(C)を0にして、(B)と(D)で調整だが、動作の保証なし)` | (if 19 or less, set (C) to 0 and tune with (B) and (D), but no guarantee it works) |  |
| 93 | `(58以上なら、A(できればA')のウェイトの間にALLCONTROLをはさむ必要がある)` | (if 58 or more, ALLCONTROL has to go in during the wait of A (preferably A')) |  |
| 108 | `ルイージがビックリするモーション（現在は省略）` | Luigi's startled motion (left out for now) |  |
| 114 (×2) | `ここまでを調整してフレーム数を合わせる` | tune up to here to match the frame count |  |
| 116 | `ここからは、調整しない！！` | from here on, don't tune!! |  |
| 133 | `ここは調整しなければならない部分！！(BOSS_FIRE_STOP_TIME)` | This is the part that must be tuned!! (BOSS_FIRE_STOP_TIME) |  |
| 134 | `(約20〜約350フレームまではここの調整だけで可能)` | (from about 20 to about 350 frames this tuning alone will do) |  |
| 135 | `(この部分の最後から　BOSS_FIRE_STOP_TIME　直前の部分に` | (insert an ALLCONTOROL tag between the end of this part and just before | continues |
| 136 | `ALLCONTOROLのタグを挿入すればそれで可能)` | BOSS_FIRE_STOP_TIME and that's it) | end of the sentence; ALLCONTOROL sic |
| 165 | `<WAIT>(2) -----------------(F)ここからノンコントロールまで60フレーム` | ----(F) 60 frames from here to non-control |  |
| 170 | `<ALLSTART>戦闘開始` | (ALLSTART) battle starts |  |

### event67

`Event/event67.szp:event67/text/event67.txt`: 8 Japanese lines; eventinfo: map10, map11, map13. Return from a boss map.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント６７` | event 67 | header |
| 3 | `「ボスマップからの帰還」` | "Return from a boss map" |  |
| 6 | `LUIGISTOPはしちゃダメ！！` | Don't do LUIGISTOP!! |  |
| 12 | `「ラスボスクッパからの帰還」` | "Return from the final boss, Bowser" |  |
| 24 | `「ボステレサマップからの帰還」` | "Return from the boss Boo map" |  |
| 37 | `「影ボスマップからの帰還」` | "Return from the shadow boss map" |  |
| 50 | `「赤ちゃんボスマップからの帰還」` | "Return from the baby boss map" |  |
| 60 | `<CASE>"46off"ここにくることはないはずです。` | (case 46off) It should never come here. |  |

### event68

`Event/event68.szp:event68/text/event68.txt`: 9 Japanese lines; eventinfo: map2. Telescope.

| Line | Japanese | English | Note |
|---|---|---|---|
| 3 | `望遠鏡` | telescope | header |
| 24–60 | `<BGM>(6)サウンド再生` … `<BGM>(53)サウンド再生` | sound playback | BGM label; 2 lines |
| 43 (×2) | `鼻歌に復帰` | back to the humming |  |
| 49 | `星屑銀河` | Stardust Galaxy | label, apparently a tune name **(?)** |
| 69 | `<FLAGON>(52)終了判定` | end check | flag comment |

### event69

`Event/event69.szp:event69/text/event69.txt`: 6 Japanese lines; eventinfo: map2. Release of the Boos.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `テレサの解放` | release of the Boos | header |
| 12 | `<GENON>"demo_tele"テレサ起動` | start the Boo (GENON "demo_tele") |  |
| 23 | `計435フレーム` | 435 frames in all |  |
| 33 | `<SE>(226)朝川君` | Asakawa | SE label: a surname with -kun |
| 41 | `<FLAGON>(73)!!!テレサを解放したフラグ!!!` | !!! flag: Boos released !!! |  |
| 49 | `博士の通信` | Professor's transmission |  |

### event71

`Event/event71.szp:event71/text/event71.txt`: 3 Japanese lines; eventinfo: map2. Boo turns around before the boss Boo.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント７１` | event 71 | header |
| 24 | `<FLAGON>(171)テレサ振り向けフラグ` | flag that turns the Boo around |  |
| 51 | `この後、ボステレサ登場のイベントがあるので、ライトや時間などは戻しません。` | The boss Boo's entrance event follows, so lights, time and so on are not restored. |  |

### event72

`Event/event72.szp:event72/text/event72.txt`: 18 Japanese lines; eventinfo: map11. Boss Boo intro, as a list of camera frame ranges.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント７２` | event 72 | header |
| 3 | `ボステレサと戦う前のデモ` | demo before fighting the boss Boo |  |
| 19 | `カメラ再生スタート` | start camera playback |  |
| 20–88 | `フレーム1〜169` … `フレーム491〜550` | frames A–B | frame range of the camera cut; 7 lines |
| 31 | `ルイージズームアップ上向き始める` | zoom in on Luigi, he starts looking up |  |
| 46 | `カメラ固定　テレサ落下` | camera fixed, Boo falls |  |
| 68 | `カメラ切り替え・カメラ揺れる` | camera cut, camera shakes |  |
| 72 | `エフェクト入れる` | add effects |  |
| 79 | `砂埃が消え、ルイージアップへ` | dust clears, cut to Luigi close-up |  |
| 87 | `笑うテレサにアップ・カメラ終了` | close-up on the laughing Boo, camera ends |  |
| 100 | `<BGM>(22)戦闘ＢＧＭ` | battle BGM |  |

### event73

`Event/event73.szp:event73/text/event73.txt`: 41 Japanese lines; eventinfo: map2. Check before Bowser; the boss Boo's lines and Boo-count cases.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント７３` | event 73 | header |
| 3 | `クッパと戦う前の判定` | check before fighting Bowser |  |
| 26 (×2) | `<CHECKTELESA>(35)(36)(37)(38)(39)前の値より大きく，後ろの値以下の場所に飛びます。` | (CHECKTELESA) jumps to the case greater than the previous value and at most the next one. | explains the tag |
| 61 | `<SPEAK>(0)しろい　てぶくろ！` | White gloves! | draft line, boss Boo |
| 65 | `<SPEAK>(1)キュートな　おひげ！！` | Cute mustache!! | draft line |
| 67 | `<SPEAK>(2)やわらかな　ドタぐつっ！！` | Soft clodhoppers!! | draft line |
| 70 | `<SPEAK>(3)お、おまえ、` | Y-you... | draft line, first words only |
| 71 | `どうやって　あそこから・・・` | how did you get out of there... | continuation |
| 73 | `<SPEAK>(4)・・・・・・` | ...... | draft line |
| 75 | `<SPEAK>(5)・・・あれ？` | ...Huh? | draft line |
| 81 | `<SPEAK>(6)なんだ、べつじん　じゃねえか。` | What, you're somebody else. | draft line |
| 91 | `<SPEAK>(7)・・・なに？` | ...What? | draft line |
| 94 | `<SPEAK>(8)ひとの　やしきに　あがりこんで` | Barging into someone's mansion... | draft line, first words only |
| 102 | `<SPEAK>(9)・・・えっ？` | ...Eh? | draft line |
| 104 | `<SPEAK>(10)ふんっ！` | Hmph! | draft line |
| 107 | `<SPEAK>(11)ああ、もう！` | Oh, come on! | draft line |
| 109 | `<SPEAK>(12)おーい、やしきじゅうの　なかまたち。` | Hey, all my friends throughout the mansion. | draft line |
| 112 | `<SPEAK>(13)・・・・・・・・・・・・・・・！` | ...............! | draft line |
| 116 (×6) | `<BGM>(44)ぶっとばしBGM` | blow-away BGM |  |
| 118 | `<SPEAK>(14)とんでけーー！！` | Fly awa~ay!! | draft line |
| 121 (×6) | `<WAIT>(60)ボステレサの掛け声台詞表示時間` | display time of the boss Boo's shout |  |
| 145 | `共通処理。テレサの数チェック・分岐処理(マリオの絵の部屋の前)` | Common processing: Boo count check and branching (in front of the Mario painting room) |  |
| 154 | `ボステレサの台詞` | the boss Boo's lines |  |
| 156 | `<CASE>"30" テレサ20未満` | fewer than 20 Boos | case |
| 207 | `<CASE>"40" 20以上25未満` | 20 to under 25 | case |
| 258 | `<CASE>"45" 25以上30未満` | 25 to under 30 | case |
| 309 | `<CASE>"48" 30以上34未満` | 30 to under 34 | case |
| 412 | `<CASE>"over_40" 　テレサはこの通路までこないので、なくても大丈夫だとは思います。。` | The Boos never reach this corridor, so it should be fine without it.. | case over_40 |

### event74

`Event/event74.szp:event74/text/event74.txt`: 19 Japanese lines; eventinfo: map0, map2. Warp to the Bowser battle, as a list of camera frame ranges.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント７４` | event 74 | header |
| 3 | `クッパ戦へのワープ` | warp to the Bowser battle |  |
| 13 | `<BGM>(49)デモ開始` | demo start | BGM label |
| 24–76 | `!!!足助っち` … `足助っち` | Asuke-cchi | a surname with a nickname suffix, marking a camera range; 2 lines |
| 73–138 | `301〜348` … `877〜909` | frames A–B | frame range of the camera cut; 10 lines |
| 90 | `<BGM>(52)クッパＢＧＭ` | Bowser BGM |  |
| 128 | `<SE>(96)吸い込みＳＥ` | vacuum SE |  |
| 156 | `BGM>50)ホワイトイン開始` | (BGM 50) white-in start |  |

### event75

`Event/event75.szp:event75/text/event75.txt`: 15 Japanese lines; eventinfo: map9. Bowser intro, as a list of camera frame ranges.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント７５` | event 75 | header |
| 3 | `クッパ戦の戦闘前のデモ` | demo before the Bowser battle |  |
| 8 | `<BGM>(50)クッパ` | Bowser | BGM label |
| 29–88 | `2〜353` … `930〜1059` | frames A–B | frame range of the camera cut; 10 lines |
| 111 | `<BGM>(51)バトル開始` | battle start | BGM label |

### event76

`Event/event76.szp:event76/text/event76.txt`: 1 Japanese lines; eventinfo: map2. "Room of confusion" (?).

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `迷いの部屋：迷いが晴れたイベント` | Room of confusion **(?)**: event when the confusion clears | header |

### event77

`Event/event77.szp:event77/text/event77.txt`: 9 Japanese lines; eventinfo: map2, map6, map9, map10, map11, map13. Furniture messages.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `家具メッセージイベント` | furniture message event | header |
| 4 | `（COUNTUPを使っていなければ、プログラムで上書きできる）` | (if COUNTUP isn't used, the program can overwrite it) |  |
| 5 | `COUNTJMP2(0)で家具メッセージの種類を判別します。` | COUNTJMP2(0) tells which furniture message it is. |  |
| 7 | `カウンターは岩本さんがセットしてくれるので` | Iwamoto sets the counter for us, so |  |
| 16 | `判別` | identify | section header; also in event78 |
| 227 | `38はシャワーを倒したフラグ` | 38 is the flag for having beaten the shower (ghost) |  |

### event78

`Event/event78.szp:event78/text/event78.txt`: 27 Japanese lines; eventinfo: map2. Heart messages, one case per portrait ghost.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `ハートメッセージイベント` | heart message event | header |
| 21 | `父` | father | ghost label |
| 28 | `母` | mother | ghost label |
| 35 | `ベビー` | baby | ghost label |
| 47 | `ダンサー` | dancer | ghost label |
| 54 | `大食い` | big eater | ghost label |
| 61 | `執事` | butler | ghost label |
| 91 | `犬` | dog | ghost label |
| 98 | `占い師` | fortune-teller | ghost label |
| 105 | `ビルダー` | builder | ghost label |
| 112 | `シャワー` | shower | ghost label |
| 119 | `ばーさん` | granny | ghost label |
| 126 | `ハスラー` | hustler (pool player) | ghost label |
| 140 | `ダンサー２` | dancer 2 | ghost label |
| 147 | `女の子` | girl | ghost label |
| 154 | `ツボーン` | Tsubōn | ghost label **(?)** |
| 161 | `電話おじさん` | telephone man | ghost label |
| 165 | `<CASE>"61off"停電前` | before the blackout |  |
| 169 | `<CASE>"61on"停電後` | after the blackout | case/line label |
| 175 (×3) | `からくり人形` | clockwork doll | ghost label |
| 196 | `冒険家` | adventurer | ghost label |

### event79

`Event/event79.szp:event79/text/event79.txt`: 1 Japanese lines; eventinfo: map6. Event-parameter tag.

| Line | Japanese | English | Note |
|---|---|---|---|
| 11 | `イベントに打ったイベントパラメータによって処理を変えるタグ。` | A tag that changes what it does according to the event parameter set on the event. |  |

### event82

`Event/event82.szp:event82/text/event82.txt`: 5 Japanese lines; eventinfo: map2. Painter's end.

| Line | Japanese | English | Note |
|---|---|---|---|
| 1 | `画家の最後` | the painter's end | header |
| 32 | `<GENON>"dm_gaka"これでチャンスモーションに移行` | (GENON "dm_gaka") with this it moves to the chance motion |  |

### event84

`Event/event84.szp:event84/text/event84.txt`: 3 Japanese lines; eventinfo: map2. Handle flag and puzzle-solved sound.

| Line | Japanese | English | Note |
|---|---|---|---|
| 12 | `<FLAGON>(63)ハンドルフラグ` | handle flag |  |

### event85

`Event/event85.szp:event85/text/event85.txt`: 8 Japanese lines; eventinfo: map2. Boo check in front of the balcony.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント８５` | event 85 | header |
| 3 | `バルコニー前チェックテレサ` | check-Boo in front of the balcony |  |
| 4 | `（a1,a2,a3,b1,b2,b3は使わないことにしました。）` | (we decided not to use a1, a2, a3, b1, b2, b3.) |  |
| 18 | `<CHECKFLAG>(81)"81on""81off"念のためぼすてれさ戦以降はこのイベントを起こさない。（中嶋）` | Just in case, don't trigger this event after the boss Boo battle. (Nakajima) |  |
| 56 | `二回目以降の遭遇` | second and later encounters |  |
| 229 | `初めての遭遇` | first encounter |  |

### event88

`Event/event88.szp:event88/text/event88.txt`: 7 Japanese lines; eventinfo: map2. Mario's painting taken home.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント８８` | event 88 | header |
| 3 | `マリオの絵、持ちかえりデモ` | Mario's painting, take-home demo |  |
| 24 | `この下のメッセージ部分は変更してください。（足助）` | Please change the message part below this. (Asuke) | signed note |
| 111 | `<BGM>(39)マリオの絵のＢＧＭ` | Mario painting BGM |  |
| 119 | `これより上のメッセージ部分は変更してください。（足助）` | Please change the message part above this. (Asuke) | signed note |

### event90

`Event/event90.szp:event90/text/event90.txt`: 2 Japanese lines; eventinfo: map9. Bowser's death leads back to the Mario painting room.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `イベント９０` | event 90 | header |
| 3 | `「クッパ死亡デモ→マリオの絵の部屋帰還」` | "Bowser death demo → return to the Mario painting room" |  |

### event91

`Event/event91.szp:event91/text/event91.txt`: 3 Japanese lines; eventinfo: map2. Stick mashing.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `レバガチャ` | stick mashing | header |

### event93

`Event/event93.szp:event93/text/event93.txt`: 13 Japanese lines; eventinfo: map2. Phone calls.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `電話の声` | phone voice | header |
| 9 | `２回目電話` | 2nd call |  |
| 20 | `<FLAGOFF>(11)電話起動フラグのオフ！` | phone start flag off! |  |
| 27 | `１回目電話` | 1st call |  |
| 29–59 | `<FLAGOFF>(11)電話起動フラグのオフ` … `<FLAGOFF>(191)電話起動フラグのオフ` | phone start flag off | 2 lines |
| 74 (×2) | `<FLAGON>(192)ラスト電話フラグ` | last-call flag |  |
| 113 | `<FLAGON>(191)もっかい電話フラグ` | call-again flag |  |

### event94

`Event/event94.szp:event94/text/event94.txt`: 6 Japanese lines; eventinfo: map2. Last phone call.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `ラスト電話の声` | voice of the last phone call | header |
| 15 | `<FLAGOFF>(192)電話フラグのオフ！` | phone flag off! |  |
| 58 | `<FLAGON>(10)電話起動イベントの終了判定` | end check of the phone start event |  |
| 64 | `<FLAGON>(91)敵出現フラグ` | enemies-appear flag |  |

### event96

`Event/event96.szp:event96/text/event96.txt`: 3 Japanese lines; eventinfo: map2. Boo count check.

| Line | Japanese | English | Note |
|---|---|---|---|
| 2 | `テレサチェック　イベント９６` | Boo check, event 96 | header |
| 8 | `<CHECKTELESA>(9)(14)(18)(19)(20)前の値より大きく、後ろの値以下の場所に飛びます。` | (CHECKTELESA) jumps to the case greater than the previous value and at most the next one. | explains the tag |

## Uncertainties

- Readings marked **(?)** above. The main ones:
  - `ミエール` (Miēru) as the fortune-teller's draft name;
  - `ツボーン` (Tsubōn) as a ghost name;
  - `れいかんが　わかん` read as 霊感が湧かん;
  - `気分明快`, possibly a slip for 気分爽快;
  - `星屑銀河` as a tune name;
  - `迷いの部屋` ("Room of confusion");
  - the meaning of `アメリカ版より`.
- Field `0x1796DED` of `jmp/eventinfo` is read as the event number because its values match the event files on disc. The field is not named yet, and the code that starts events has not been traced. Event 26 could still be started some other way, for example by number from code or from another script.
- We infer that the script reader ignores the Japanese after tags and on free-text lines, because the USA game shows no Japanese. We have not traced the parser.
- The scan is heuristic. In binary members it would miss kanji-only text and strings with fewer than three distinct double-byte characters. As a cross-check, every `.txt`, `.csv` and `.blo` member that contains kana bytes was compared with the scan, and all of them are reported. The `.sls` members with kana bytes are binary.
