# Japanese text and English translations (GLME01)

All translations are our own. Uncertain readings are marked **(?)**.
`tools/dol_sjis.py` lists every Japanese string in `main.dol`. Japanese text
in the disc's data files is covered in `docs/japanese_text_disc.md`.

## Strings in `main.dol`

### Player debug overlay (`Player_DrawPass` (`800B172C`), unused; see `unused.md`)

| Address | Japanese | English |
|---|---|---|
| `80359C20` | `ホコリ %dmg` | Dust: %d mg |
| `80359C2C` | `れいき %dcc` | Spirit energy ("reiki", 霊気): %d cc |
| `80359C38` | `みず %dml` | Water: %d ml |
| `80359C44` | `ハート %d` | Heart: %d |

### Font test (`FontTest_Draw`)

`FontTest_Draw` prints the 12 strings listed through the pointer table at
`0x80304BEC`, one row every 32 pixels, using `J2DPrint`. It only does this when
the u16 at `0x804D8488` is nonzero, and no code in this build ever writes that
value, so the test never shows in retail. The rows are character sets for
checking the font's glyphs. The last character of most rows is repeated,
apparently as padding.

| Address | Row | Contents |
|---|---|---|
| `803049B0` | 1 | Kanji: 一 one, 人 person, 止 stop, 日 day/sun, 手 hand, 火 fire, 地 ground, 下 below, 足 foot, 所 place, 明 bright, 暗 dark, 音 sound, 何 what, 右 right, 左 left, 押 push, 出 out, 赤 red |
| `803049DC` | 2 | Kanji: 押 push, 出 out, 赤 red, 上 up, 下 down, 生 life, 中 middle, 金 gold/money, 引 pull, 青 blue, 行 go, 大 big, 小 small, 白 white, 東 east, 西 west, 南 south, 北 north, 絵 picture |
| `80304A08` | 3 | Kanji: 扱 handle, 電 electricity, 読 read, 画 picture, 源 source, 発 emit, 表 surface/table, 従 follow, 込 include, 面 face/surface, 説 explain, 示 show, 書 write, 取 take, (体 指) body, finger |
| `80304A30` | 4 | Full-width digits interleaved with punctuation, then 「ルイ〜ジ・マンション」, the Japanese title *Luigi Mansion* written with a wave dash |
| `80304A70` | 5 | Hiragana あ–ご (a, small a–o, ka–go), then symbols ♪ □ △ ※ ☆ ◇ ＊ |
| `80304AAC` | 6 | Hiragana さ–ど, then 絵 上 本 (picture, up, book) |
| `80304AE0` | 7 | Hiragana な–ぽ |
| `80304B0C` | 8 | Hiragana ま–ん |
| `80304B38` | 9 | Katakana ア–ゴ |
| `80304B64` | 10 | Katakana サ–ド |
| `80304B94` | 11 | Katakana ナ–ポ |
| `80304BC0` | 12 | Katakana マ–ン, ／ |

After the pointer table, still inside the same data object, is a second set
of sample strings. Nothing in this build references them:

| Address | Japanese | English |
|---|---|---|
| `80304C1C` | `alphabet 123` | (ASCII) |
| `80304C2C` | `０１２３日本語サンプルです。` | "0123 This is a Japanese sample." |
| `80304C4C` | `０１２３４５６７８９` | full-width digits |
| `80304C64` | `ａｂｃｄｅｆｇｈｉｊ` | full-width lower case |
| `80304C7C` | `ＡＢＣＤＥＦＧＨＩＪ` | full-width upper case |
| `80304C94` | `あかさたなはまやらわ` | first kana of each row of the syllabary (a, ka, sa, ta, na, ha, ma, ya, ra, wa) |
| `80304CAC` | `イロハニホヘトチリヌ` | start of the *iroha* ordering (i ro ha ni ho he to chi ri nu) |
| `80304CC4` | `：，、．。〜！？’−` | punctuation |
| `80304CDC` | `０ａＡあアいウえオか` | mixed scripts and widths |
| `80304CF4` | `０１２３４５６７８９` | full-width digits |

### Leftover system message (unreferenced)

| Address | Japanese | English |
|---|---|---|
| `80306454` | `コントローラ１が` | "Controller 1 is" |
| `80306468` | `せつぞくされていません` | "not connected." |

The two halves sit directly after the 3-entry pointer table at `0x80306448`.
That table points to the English fatal-error message, "An error has occurred.
Turn the power OFF / and check the NINTENDO GAMECUBE(TM) / Instruction
Booklet...", which `SysMsg_DrawFatalError` draws. No pointer or instruction references
the Japanese lines, and the USA build has no English "controller not
connected" message.

### Other

| Address | Japanese | English | Notes |
|---|---|---|---|
| `80359DA8` | `パラメータファイル(*.prm)` | "Parameter file (*.prm)" | A Windows-style file-dialog filter, apparently left over from a PC-side parameter editor (the game loads `.prm` files such as `/param/ctp/%s.prm`). It sits in the data after `__vt__6Player`; nothing references it. |
| `80394188` | `　！”＃＄％＆’（）…ｚ｛｜｝〜` | full-width ASCII (U+0020–U+007E) | A conversion table read by `JUTResFont_GetFontCode` (JSystem text code), not text. |

## Ending textures (`Ending/*.bti`, not loaded by the USA build)

The USA ending loads `Ending/ENGLISH/*E.bti`. The Japanese originals sit
alongside them in `Ending/` (see `unused.md`). Our translations:

| File | Japanese | English |
|---|---|---|
| `end_ms.bti` | 「こうして、オバケ騒動は一件落着　"オバケの絵"が戻ってよろこんだ　オヤ・マー博士はルイージの集めたお宝で、彼に新しい家をプレゼントしてくれました。」 | "And so the ghost uproar was settled. Delighted to have his 'ghost paintings' back, Professor Oya Mā used the treasure Luigi had collected to present him with a new house." (オヤ・マー博士 is the professor's Japanese name; the English texture uses E. Gadd.) |
| `mes_b.bti` | ルイージマンションは　ゆめと　消える。 | "Luigi's Mansion vanishes like a dream." |
| `mes_b1.bti` | うーん・・・　現実は、きびしかった。 | "Hmm... reality was harsh." (no English counterpart on the disc) |
| `mes_g.bti` | 新・ルイージマンションへ　ようこそ！ | "Welcome to the new Luigi's Mansion!" |
| `mes_V.bti` | 祝・豪華ルイージマンション　完成！ | "Congratulations! The deluxe Luigi's Mansion is complete!" |
| `sosite.bti` | そして・・・博士からのプレゼント！ | "And then... a present from the Professor!" (no English counterpart on the disc) |
| `me_kan.bti` | おわり | "The End" |
| `ra_A.bti`…`ra_H.bti` | ランクA … | "Rank A" (one file per rank letter) |

## Japanese words in internal object names

The object-type table (`docs/object_table.md`) uses romanised Japanese for
many names. These are our readings of the recognisable ones. Prefixes and
abbreviations are often guesses. The names of movements and code classes are explained in
[the wiki](../wiki/Learn-Japanese.md).

| Name(s) | Reading | Meaning |
|---|---|---|
| `oba`, `oba00g`…`oba23g`, `obasoul` | obake | ghost (`obasoul`: ghost soul) |
| `banaoba` | banana + obake | banana ghost |
| `situji` | shitsuji 執事 | butler |
| `obaasan` | obāsan | grandmother / old woman |
| `tenjyo`, `tenjyo2` | tenjō 天井 | ceiling |
| `kinopio`, `kinopio2` | Kinopio | Toad (the character's Japanese name) |
| `uranai` | uranai 占い | fortune-telling / fortune-teller |
| `denwa` | denwa 電話 | telephone |
| `turara`, `bturara` | tsurara 氷柱 | icicle |
| `takara1`, `gtakara1`, `rtakara1`, `btakara1`, `wtakara1`, `ytakara1` | takara 宝 | treasure; the first letter is probably a colour (g, r, b, w, y) **(?)** |
| `lohakase`, `dhakase`, `dhakase2` | hakase 博士 | professor |
| `gaka` | gaka 画家 | painter |
| `isu01`, `isu02` | isu 椅子 | chair |
| `keito1`…, `okeito1` | keito 毛糸 | yarn / ball of wool |
| `tabemono` | tabemono 食べ物 | food |
| `namida` | namida 涙 | tear(drop) |
| `kareki` | kareki 枯れ木 | dead tree |
| `zenmai` | zenmai ぜんまい | wind-up spring |
| `otobira` | ō-tobira 大扉 **(?)** | large door |
| `dkikai` | kikai 機械 | machine |
| `dwaku` | waku 枠 | frame |
| `ikuma` | kuma 熊 | bear (`i` prefix likely "item") |
| `inabe` | nabe 鍋 | pot (`i` prefix likely "item") |
| `piero` | piero ピエロ | clown |
| `okami` | ōkami 狼 or okami 女将 **(?)** | wolf, or landlady |
| `kopabody`, `kopahead`, `kopabom`, `kopatele`, `kopakage` | Kuppa- | Bowser (Japanese name Kuppa); `kage` 影 = shadow |
| `telesa`, `btelesa`, `bmtelesa`, `dltelesa`, `kptelesa`, `telball` | Teresa | Boo (Japanese name Teresa) |
| `heypo1`…`heypo8`, `heylance`, `heymask` | Heihō **(?)** | Shy Guy (Japanese name Heihō); lance, mask |
| `kifuta`, `edfuta` | futa 蓋 | lid |
| `kisentak`, `edsentak` | sentaku 洗濯 | laundry |
| `kiusiro`, `edusiro` | ushiro 後ろ | back / behind |
