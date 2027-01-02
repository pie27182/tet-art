# tet-art

그림: what the browser client shows and plays, made of your copy of the original game; and seasons, which are other
pictures and sounds for both clients.

**Here:** tools, and pictures that we drew ourselves. **Not here:** the game, and whatever is made of its files; the page
that shows them ([tet-web]).

    python3 -m pip install "pillow>=10.1"
    PYTHONPATH=../tet-launch python3 convert.py GAME_FOLDER ../tet-web/page [SEASON]

`GAME_FOLDER` is the one with `Tet4.exe` 1.3.4, which stays as it is. The layouts, pictures, animations, effects,
sounds, maps and texts go into `page/game/`, in about fifteen seconds. What the web site ([tet-site]) shows of
them is in `page/game/site/`. Then a browser needs nothing else.

[tet-launch] has the English captions of the pictures, for its English copy of the game. With it each picture with words
goes into the files twice, as it is and in English. Without it the English interface has Korean words in many places.

The site has the pictures of the original site too, and `website.py` cuts them. They come from the folder
`original-site/` where you run this, laid out as on Hangame's server. What is not there is fetched from that server,
which still has them, and kept in the folder, so the next time nothing is fetched: keep a copy of it.

| | |
|---|---|
| `convert.py` | the game's files as `.pack` files for browsers; what one looks like is at its top |
| `website.py` | the pieces of the original web site: from which picture each is, and where words are taken out |
| `seasons/` | [what a season is and how to make one](seasons/README.md), with `winter` as an example |
| `look/` | [how to draw a picture with words](look/README.md) for the browser's English interface |
| `test.py` | `python3 -m unittest`: what becomes of a season, and of a picture with words |

**To change how something looks,** make a season: it is for the original too. `look/` is only for what has to be
translated.

A part of [tet-pcbang](https://github.com/pie27182/tet-pcbang), which has the map and [the rules for changes][rules].

[tet-launch]: https://github.com/pie27182/tet-launch
[tet-site]: https://github.com/pie27182/tet-site
[tet-web]: https://github.com/pie27182/tet-web
[rules]: https://github.com/pie27182/tet-pcbang/blob/main/CONTRIBUTING.md
