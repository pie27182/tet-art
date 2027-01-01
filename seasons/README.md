# Seasons

A season is a folder of files that take the place of the game's files of the same name: other backgrounds, posters,
blocks, sounds. The same one is for the original and for browsers, and without one all is as it was.

[`winter`](winter) is an example: lobby, room, the banner below, and a poster that sells the title for the new year.

    python3 convert.py GAME_FOLDER ../tet-web/page seasons/winter           browsers, for all who come to this server
    python3 -m launch.season GAME_FOLDER ../tet-art/seasons/winter          Tet4.exe, in tet-launch; or its button

The second makes a copy of the game beside it, `…-winter`. `Tet4.exe` in it is the same file.

## Make one

1. A file has the path that it has in the game's folder. Capitals do not matter.
2. A picture is as large as the game's. PNG may be RGB, RGBA or with a palette. `convert.py` says what does not fit.
3. Buttons and texts that the game puts over a background keep their places, so leave the panels where they are.
4. Words in a picture are in the language of your players: the browser shows a season's pictures in English, too, as they are.
5. Draw everything yourself. A changed picture of the game is the game's, and does not belong here.

All of these were tried in both clients; the paths begin with `Tet4/`:

| | | |
|---|---|---|
| lobby | `Tet4Channel/images/Background/ChannelMainWndBg_1024.png` | 1024 × 768 |
| banner in it | `Tet4Channel/images/ETC/test_ad.gif` | 790 × 60 |
| room | `Images/TET_multiBACK.png` | 1024 × 768 |
| fields | `Images/TET_fieldbackL.png`, `TET_fieldbacks.png` | 484 × 684, 126 × 329 |
| Single Mode | `Images/Single/sg_BACK.png` | 1024 × 768 |
| blocks | `Images/mino_main.PNG`, `mino_next_16.png`, `mino_next_10.png`, `mino_sub.png` | 69 cells of 22, 16, 12 and 10 |
| shop, My Items | `Shop/ItemShop/Shop_Bg.png`, `Shop/MyItem/MyItem_Bg.png` | 1024 × 768 |
| posters in them | `Shop/Banner/Banner_Shop.PNG`, `Banner_MyItem.PNG` | 327 × 404, 327 × 305 |
| at the exit | `Tet4Channel/images/Dlg/ChannelExit/banner.png` | 308 × 316 |

The rest goes the same way: about 1,400 pictures, animations (`.hsv`), sounds and music (`Sounds/*.hso`, which are MP3, Ogg
or WAV files), maps (`Images/Map/*.tmd`), and the layouts (`xml/`), which say where everything is.

**What a click on a poster does** is in `Shop/Banner/BannerAction.ini`, for each of the two:

    [BANNER_SHOP]
    METHOD=3                0 nothing, 1 a web page, 2 a web page by way of the log-in, 3 an offer
    VALUE=PD0TT30024        the address of the page, or a product of tet-naegong's goods.txt without its period
