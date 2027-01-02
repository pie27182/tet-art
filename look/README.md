# Pictures with words, drawn for English

In Korean a browser shows the original's pictures, pixel for pixel. Many have words in them, which nobody can translate
there. In English a browser shows those that `convert.py` has painted again with the captions of tet-launch. The others
with an entry in `words.js`, and all of them if tet-launch was not there, the page draws with CSS, and writes the words
over them. The tools here measure a picture
and say how close its drawing is.

In [tet-web](https://github.com/pie27182/tet-web)'s `page/`:

| | |
|---|---|
| `look/*.css` | the drawings. `btnconfirm.png` is the class `.btnconfirm` |
| `src/words.js` | each picture that is drawn, and the Korean words on it. Without an entry it is shown as it is |
| `src/english.js` | these words in English; `src/language.js` finds their places |
| `look/theme.css` | the colours and backgrounds that all share |

## Begin

tet-web is beside this folder, and all commands are for the one above `look/`:

    python3 -m pip install pillow numpy
    npm install --no-save --prefix look playwright && npx --prefix look playwright install chromium
    python3 look/index.py GAME_FOLDER                     look/orig/*.png and look/index.json, for the other tools

Git ignores what these write, and `look/work/`.

## Draw one

1. `python3 look/measure.py btnconfirmblack 0` tells the gradients, the edges and the corner of a cell, ready for CSS.
2. Write the rules into `look/work/me/look.css` and the words into `look/work/me/words.js`:

       /* 확인, black: OK */
       .btnconfirmblack::before { inset: 0; border: 2px solid #c2c2c280; border-radius: 7px; }
       .btnconfirmblack::after {
           inset: 2px; border: 1px solid #636363; border-radius: 4px;
           background: linear-gradient(#7d7d7d .5px, #7c7c7c 2px, #575757 20px, #565656) padding-box;
       }

       export const WORDS = { btnconfirmblack: [["확인", 27, 10, "small"]] };

3. `node look/check.mjs look/work/me btnconfirmblack` compares. GOOD is a mean difference of 1.5 of 255 at most, and no more
   than 0.5 % of the pixels off by 24. Here every state is but the one under the mouse, which has to be written yet. Then
   look at `look/work/me/check/btnconfirmblack.png`: original, drawn, difference.
4. `node look/add.mjs look/work/me AREA` puts both into tet-web, the rules as `look/AREA.css`.
5. `node look/check.mjs site btnconfirmblack`, and `node look/sheet.mjs OUT.png btnconfirmblack` for the two in large. Then
   look at the screen itself.

## What you write

- **A button** is one element for four pictures side by side: normal, disabled, under the mouse, pressed. A tab or a check box
  has four more for `.checked`. Write what a state changes: `:disabled`, `:hover:not(:active)`, `:active`.
- **A picture with parts** has `[data-part="0"]`, `"1"`, ... For parts that differ in their words: `["0|1|2", x, y]`.
- **The layers** are the element, its `::before` and its `::after`. The words are above them.
- **Words** are `[words, x, y, class]`, from their upper left corner. `strong` is Mona 12 bold, for buttons and titles;
  `plain` Mona 12; `small` Mona 10; `big` NeoDunggeunmo 16. Only in these sizes are the letters sharp. Their colours, edges
  and glow are in `letters.css`: `--ink`, `--edge`, `--ring`.
- **A figure, a medal or a logo** is not drawn again: `["", x, y, "piece", width, height]` shows that part of the original.
  A picture that is nothing else, or has no Korean words, has no entry.
- **Two pictures of one name** are `FOLDER-NAME`, as in `look/index.json`.
- The game looks raised: a light line above, a dark one below, gloss on the upper half, a shadow around; boxes the other way
  round. Without these a drawing looks flat, even if the numbers are good.
- Chrome 109 has to know it: no nesting, no `color-mix`, `mask` only with `-webkit-mask`.

`python3 look/screen-diff.py WINE.png CHROMIUM.png OUT` compares whole screens of both clients, in the same state and size.

Not drawn yet: some controls of the shop and of Single Mode. Least alike: `btnradio`, `gameloading`, `popup_superroom*`.
