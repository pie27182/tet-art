# tet-art

그림: what the browser client shows and plays, made of your copy of the original game. The game is **not
included**, and nothing that is made of it belongs into a repository.

    python3 -m pip install pillow
    python3 convert.py GAME_FOLDER ../tet-web/page

`GAME_FOLDER` is the one with `Tet4.exe` 1.3.4, which stays as it is. The layouts, pictures, animations, effects,
sounds, maps and texts go into `page/game/`, in about ten seconds. What a `.pack` file looks like is in
`convert.py`.

`look/` has the tools with which the English interface is drawn: they measure the original's pictures and compare
them with what the page draws. [look/README.md](look/README.md) says how. They expect [tet-web] beside this folder.

[tet-web]: https://github.com/pie27182/tet-web
