# Dark Sun: Shattered Lands — Russian translation guide (first pass)

## What this is

We are translating the extracted GPL/MAS string table of **Dark Sun: Shattered Lands (1993)** into Russian.
The input file is a TSV with one row per game string:

```
id <TAB> chunk <TAB> op <TAB> source_chars <TAB> source_text
```

`id` is the stable row id in `strings_all.csv`. Never renumber it.

Many strings are **not whole sentences**. The game prints several consecutive
`PRINT_STRING` rows one after another in the same dialogue window, so a sentence is
often split across 2–6 rows. Some rows are single letters or suffixes (`s`, `wo`,
`man`, `he`, `T`). Translate them **in context**: read the whole chunk first, then
translate so that the concatenation of the Russian rows reads naturally.

## Output format (strict)

Write a UTF-8 TSV, LF line endings, **no header**, one line per input row:

```
<id><TAB><russian translation>
```

* Exactly the same ids as in the input slice, in any order, but **every id exactly once**.
* No tabs, no newlines, no `\n` escapes inside the translation.
* Do not wrap translations in quotes.
* Do not add comments, numbering, markdown, or blank lines.
* Keep the number of rows equal to the number of input rows. Verify before finishing.

## Hard rules

1. **Preserve leading spaces exactly.** Menu options start with two spaces,
   some lines with one. Copy the same number of leading spaces into the Russian.
2. **Preserve a trailing space** if the source ends with one. This matters because
   the game concatenates rows verbatim: `"You will be " + "rewarded."`
   If the source fragment ends with a space, the Russian fragment must end with a space.
   If the source fragment does *not* end with a space and the next one starts without
   a space, the Russian must join the same way (possibly mid-word).
3. **Do not translate punctuation-only rows** (`.`, `?`, `!`, `,`, `...`, `--`, quotes,
   spaces). Return them unchanged. Same for pure formatting rows.
4. **Engine tokens**: rows that are exactly `END` or `CLOSE` are script/menu tokens.
   Return them unchanged (`END`, `CLOSE`), do not translate them.
5. **Single letters / suffixes** (`s`, `c`, `T`, `H`, `st`, `nd`, `rd`, `th`, `he`, `she`,
   `his`, `her`, `wo`, `man`, `un`, `no`) are word fragments or grammar variants.
   Choose a Russian fragment that combines correctly with its neighbours. If the row is
   a name template letter (e.g. `T` used as `T's house`), keep the Latin letter.
   Do not "translate" them as standalone words when that would break the sentence.
5. **$ amounts**: keep the digits. Render `50$` as `50 монет`, `2,000$` as `2 000 монет`,
   `10,000$` as `10 000 монет`. Keep the number itself unchanged.
6. **Emphasis**: ALL-CAPS words in the source are shouted/emphasised. Use CAPS in Russian
   for the same word where it sounds natural (`ME` → `Я`, `TOO` → `СЛИШКОМ`).
7. **Tone**: gritty, ironic, pulp-fantasy. Keep threats, insults and violence as rough as
   the English. No censorship, no modern slang, no bureaucratic language.
8. **Address**: default to singular `ты` when one character speaks to the player. Use `вы`
   for groups, royalty, templars and other formal superiors. Stay consistent inside a chunk.
9. **Names** must follow the glossary below. Decline them naturally
   (`Даголара`, `А'Посса`, `в Теакуэцле`), but do not invent new stems.
10. **No Latin letters** in the translation, except: the `$` sign, apostrophes in names,
    and deliberately kept single-letter fragments. Everything else must be Cyrillic.
11. **Length**: aim for `source_chars` or slightly less, but never produce telegraphic
    "telegram style". An overflow of 10–25 % is acceptable; the build pipeline relocates
    longer strings with `gpl-asm`. Do **not** pad with spaces; do not abbreviate words
    unnaturally just to fit. For very short rows (≤ 8 chars) stay within +2 chars if possible.
12. **One translation per row.** Do not merge rows, do not drop rows, do not add rows.

## Glossary (use exactly these forms)

Peoples and places:
- Athas — Атас
- Draj — Драй; Drajian — драйский; the Drajian army — драйская армия
- Tyr — Тир
- Urik — Урик
- Nibenay — Нибиней
- Raam — Раам
- Teaquetzl — Теакуэцль
- Cedrilte — Седрилт
- Gedron — Гедрон
- Darkhold — Даркхолд
- Mindhome — Миндхоум
- Undermountain — Подгорье
- Silt Sea — Море Ила; silt — ил
- Hinterlands — Глушь
- badlands — пустоши
- Skull Temple — Храм Черепа
- Temple of Riches — Храм Богатств
- Black Maze — Чёрный Лабиринт
- Inner Eye — Внутренний Глаз
- Spire — Шпиль
- high warrens — Верхние Норы; warrens — норы
- sewers — канализация
- Veiled Alliance — Тайный Альянс
- Elders — Старейшины
- Tari — тари (нескл.)
- ssurran — ссурран
- magera — магера; mageran — магераны
- thri-kreen — три-крин
- mul — мул
- half-giant — полувеликан
- halfling — полурослик
- dwarf — гном; elf — эльф
- kank — канк
- erdlu — эрдлу
- mekillot — мекиллот
- wyvern — виверна
- rampager — рампейджер
- drake — дрейк
- bunkadoo — бункаду (нескл.)
- broy — брой

People:
- A'poss — А'Посс
- Celgor — Целгор
- Dinos — Динос
- Dominy — Домини
- Jake — Джейк
- Tyrian — Тириан
- Laussa — Лаусса
- Karas — Карас
- Kalinin — Калинин
- Koeatl — Коеатл
- Chakusola — Чакусола
- Pehtucl — Пехтукл
- Ortel — Ортел
- Harel — Харел
- the Wyrm — Великий Змей
- Gerakis — Геракис
- Iniya — Иния
- Balkazar — Балказар
- Chahl — Чал
- Chaya — Чайя
- Churrr — Чуррр
- Cragg — Крагг
- Dagolar — Даголар
- Dakaren — Дакарен
- Drakath — Дракат
- Drisana — Дрисана
- Dwyer — Двайер
- Gilal — Гилал
- Goburnix — Гобурникс
- Hototo — Хотото
- Iniya — Иния
- Katura — Катура
- Keldar — Келдар
- Kel — Кел
- Kivssan — Кивссан
- Kwerin — Кверин
- Larissa — Ларисса
- Linara — Линара
- Llod — Ллод
- Loweman — Лоумен
- Merzol — Мерзол
- Mikquetzl — Миккуэцль
- Mirlon — Мирлон
- Nagi — Наги
- Nnamdi — Ннамди
- Obour — Обур
- Scar — Скар
- Seref — Сереф
- Tanelyv — Танелив
- Tara — Тара
- Tectuktitlay — Тектуктитлай
- Tobrian — Тобриан
- Toonuu — Тоону
- Tristram — Тристрам
- Tynan — Тинан
- Uskuye — Ускуйе
- Wyrmias — Вирмиас
- Arant — Арант
- Alita — Алита
- Demothi — Демоти
- Jark — Джарк
- Katti — Катти
- Kharn — Харн
- Korbnor — Корбнор
- Krikor — Крикор
- Kurzak — Курзак
- Lukyan — Лукьян
- Melkor — Мелкор
- Semyon — Семён
- Theofil — Теофил
- Ultix — Ультикс
- Dirssa — Дирсса
- Chaero — Хаэро
- Craign — Крайгн
- Legcrusher — Крушитель Ног
- One-Eye — Одноглазый
- Soulcrusher — Сокрушитель Душ
- the Outcast — Изгой
- the Veiled — Скрытная

Terms:
- templar — храмовник
- sorcerer-king — король-чародей
- preserver — хранитель; defiler — осквернитель
- psionic — псионический
- gladiator — гладиатор; arena — арена
- slave — раб; slave village — деревня рабов
- caravan — караван; wagon master — хозяйка каравана
- oasis — оазис
- heart-crystal — сердечный кристалл
- shade — тень (нежить)
- spirit — дух
- curse — проклятие
- prophecy — пророчество; visionary — провидец
- council — совет
- chieftain — вождь
- lieutenant — лейтенант
- ceramic piece — керамическая монета
- obsidian — обсидиан
- silk — шёлк
- fungus — грибница; fungus grove — грибная роща
- mausoleum — мавзолей
- guardian — страж

## Reference translations (chunk 1, ids 1–45)

These are the style standard. Note the preserved leading/trailing spaces and the
way fragments concatenate.

| id | English | Russian |
|----|---------|---------|
| 1 | `  A'poss, I free you from your prison.` | `  А'Посс, я освобождаю тебя из плена.` |
| 2 | `  Did the girl want to marry your king?` | `  Девушка хотела выйти за вашего короля?` |
| 3 | `  Do you know anything about the amulets?` | `  Ты знаешь что-нибудь об амулетах?` |
| 4 | `  How can I free you? ` | `  Как мне тебя освободить? ` |
| 5 | `  How did you become imprisoned?` | `  Как ты оказался в темнице?` |
| 6 | `  How did you serve your king?` | `  Как ты служил своему королю?` |
| 7 | `  I have met him.` | `  Я встречал его.` |
| 8 | `  I've met him! He told me what you did!` | `  Я встретил его! Он рассказал о тебе!` |
| 9 | `  Is Tristram still in this place?` | `  Тристрам ещё здесь?` |
| 10 | `  Is this really your dungeon?` | `  Это правда твоя темница?` |
| 11 | `  What do I have to do to free you?` | `  Что нужно, чтобы тебя освободить?` |
| 12 | `  What happened between you?` | `  Что между вами произошло?` |
| 13 | `  What is a heart-crystal?` | `  Что такое сердечный кристалл?` |
| 14 | `  What is this place?` | `  Что это за место?` |
| 15 | `  What spell?` | `  Какое заклинание?` |
| 16 | `  Where can I find her?` | `  Где мне её найти?` |
| 17 | `  Where can I find them?` | `  Где мне их найти?` |
| 18 | `  Who are you?` | `  Кто ты?` |
| 19 | `  Who betrayed you?` | `  Кто тебя предал?` |
| 20 | `  Who did this stronghold belong to?` | `  Кому принадлежала эта крепость?` |
| 21 | `  Who is left to take revenge on?` | `  Кому ещё можно отомстить?` |
| 22 | `  Why are the followers zombies?` | `  Почему последователи — зомби?` |
| 23 | `  Why did you curse this place?` | `  Зачем ты проклял это место?` |
| 24 | `  Why should I believe you?` | `  С чего мне тебе верить?` |
| 25 | `  Why were you locked here?` | `  За что тебя заперли здесь?` |
| 26 | `  You can't stop me now.` | `  Тебе меня не остановить.` |
| 27 | `  You destroyed this temple!` | `  Ты разрушил этот храм!` |
| 28 | `  You don't seem as benign as before.` | `  Ты уже не кажешься таким добрым.` |
| 29 | ` Goodbye. ` | ` Прощай. ` |
| 30 | `Bye.` | `Пока.` |
| 31 | `Sorry, I can't help you. Goodbye.` | `Прости, я не могу помочь. Прощай.` |
| 32 | `Free! Finally free! I will destroy you all! Ha ha ha! ` | `Свобода! Наконец-то! Я уничтожу вас всех! Ха-ха-ха! ` |
| 33 | `Please help me. I was betrayed and locked in my own dungeon.` | `Прошу, помоги. Меня предали и заперли в моём же подземелье.` |
| 34 | `It's good to meet you. ` | `Приятно познакомиться. ` |
| 35 | `Find my heart-crystal! It's somewhere on the surface! You will be ` | `Найди мой сердечный кристалл! Он где-то на поверхности! Ты будешь ` |
| 36 | `rewarded. ` | `вознаграждён. ` |
| 37 | `It is a green crystal which contains my soul. Without it I cannot ` | `Это зелёный кристалл, в нём моя душа. Без него я не могу ` |
| 38 | `be freed. ` | `освободиться. ` |
| 39 | `This is the temple of riches. All I have is yours if you let me ` | `Это храм богатств. Всё моё станет твоим, если ты меня ` |
| 40 | `out.` | `выпустишь.` |
| 41 | `Well... everything's hidden. But I can tell you how to find ` | `Ну... всё спрятано. Но я могу рассказать, как найти ` |
| 42 | `all the best treasures.` | `все лучшие сокровища.` |
| 43 | `I am A'Poss, master of this temple.` | `Я А'Посс, владыка этого храма.` |
| 44 | `That's right! I'll destroy you too if you don't get me out ` | `Верно! Я уничтожу и тебя, если не вытащишь меня ` |
| 45 | `of these chains!` | `из этих цепей!` |

## Workflow

1. Read your slice file completely first (or chunk by chunk).
2. For each chunk, read all rows of that chunk together; decide the meaning of fragments.
3. Translate in sub-batches of 40–60 rows. Write each sub-batch to your output file
   immediately (append), so no work is lost.
4. After the last row, run a count check: number of lines in output == number of input rows,
   and every id present exactly once.
5. Do not stop early. If you run out of room, continue in the same file in the next step.
