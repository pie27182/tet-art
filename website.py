"""The pictures of the original web site, for tet-site: fetches them once, and cuts the pieces.

They come from the folder that holds them already, and only what is not there from Hangame's own server, which still
has them. Korean words are taken out of a picture, and tet-site writes English ones in their place. Each piece is a
file of its own.
"""
import io
import struct
import time
import urllib.request
import zlib
from pathlib import Path

from PIL import Image

SERVER = "https://images.hangame.co.kr/hangame/tetris/beta/"
MAIN, SUB, SCHOOL = "img/main/", "img/sub/", "img/sub/school/"

# A piece is a picture, or [picture, what of it, where there are words in that...]; of a Flash file, the picture of a number
PIECES = {
    # every page
    "sky": SUB + "bg_wrap1.jpg", "sky-home": MAIN + "bg_wrap4.jpg",
    "sky-row": SUB + "bg_body1.jpg", "sky-row-home": MAIN + "bg_body.gif",
    "menu-tab": ["flash/m_navi.swf#247", (49, 0, 138, 44)], "menu-bar": ["flash/m_navi.swf#247", (140, 40, 464, 78)],
    "login-title": MAIN + "tit_login.gif", "login-title-home": MAIN + "tit_login2.gif", "login-id": MAIN + "tx_id.gif",
    "login-pw": MAIN + "tx_pw.gif", "login-button": MAIN + "btn_login.gif", "login-home": MAIN + "bg_login1.gif",
    "band": SUB + "bg_sub_middle1.gif", "member-button": MAIN + "bg_note.gif",
    "channels": ["flash/s_chan.swf#127", None, (4, 44, 106, 70, 1), (141, 9, 289, 24, 1), (299, 9, 447, 24, 1), (457, 9, 605, 24, 1),
                 (296, 128, 382, 146)],
    "channels-home": ["flash/m_chan.swf#163", None, (4, 8, 74, 27, 1), (11, 102, 108, 128), (121, 67, 257, 82, 1),
                      (267, 67, 403, 82, 1), (413, 67, 549, 82, 1), (265, 187, 352, 206), (122, 5, 243, 17), (246, 5, 336, 17),
                      (339, 5, 549, 17)],
    "channel": "flash/s_chan.swf#67", "channel-on": "flash/s_chan.swf#3", "grade-bar": "flash/m_chan.swf#189",
    "grade-medals": "flash/m_chan.swf#194",
    "attendance": ["img/main/bg_present_top.gif", (0, 0, 200, 36)], "attendance-open": MAIN + "bg_present_open.gif",
    "attendance-close": MAIN + "bg_present_close.gif", "present": MAIN + "ico_present.gif",
    # the first page
    "welcome": [MAIN + "tx_welcome.gif", None, (4, 30, 142, 71, 1)], "family-menu": MAIN + "bg_family_menu.gif",
    "view-items": [MAIN + "tab_family_n01.gif", (5, 0, 205, 47), (10, 8, 88, 38)],
    "view-items-on": [MAIN + "tab_family_n01_on.gif", (5, 0, 205, 47), (10, 8, 88, 38)],
    "view-family": [MAIN + "bg_family_menu_left.gif", (5, 44, 96, 128), (45, 24, 88, 58)],
    "view-family-on": [MAIN + "bg_family_menu_left1_on.gif", None, (46, 24, 90, 58)],
    "view-graph": [MAIN + "bg_family_menu_left.gif", (96, 44, 205, 128), (40, 24, 104, 58)],
    "view-graph-on": [MAIN + "bg_family_menu_left2_on.gif", None, (47, 24, 112, 58)],
    "family": MAIN + "bg_family_cont2.gif", "shelf": MAIN + "bg_itemlist2.gif", "friend": MAIN + "bg_family_is.gif",
    "friend-me": MAIN + "bg_family_is_me.gif", "friend-none": MAIN + "bg_family_none.gif",
    "family-open": MAIN + "bg_family_hide_open.gif", "family-close": MAIN + "bg_family_hide_close2.gif",
    "card-news": MAIN + "bg_notice.gif", "card": MAIN + "bg_bottom_cont.gif", "card-tip": MAIN + "bg_tip.gif",
    "notice": MAIN + "tab_notice.gif", "notice-on": MAIN + "tab_notice_on.gif", "best": MAIN + "tab_best.gif",
    "best-on": MAIN + "tab_best_on.gif", "title-ranking": MAIN + "tit_ranking2.gif", "title-poll": MAIN + "tit_poll.gif",
    "title-tip": [MAIN + "tit_tip.gif", (0, 0, 58, 10)], "more": MAIN + "btn_more.gif", "dot": MAIN + "bu_list.gif",
    "side": [MAIN + "tab_ranking_new2.gif", None, (12, 9, 52, 24)],
    "side-on": [MAIN + "tab_ranking_new1_on.gif", None, (12, 9, 52, 24)],
    "card-head": MAIN + "bg_poll_subject2.gif", "first-1": MAIN + "ico_num1.gif", "first-2": MAIN + "ico_num2.gif",
    "first-3": MAIN + "ico_num3.gif", "first-4": MAIN + "ico_num4.gif", "spin": MAIN + "img_tip1.gif",
    "button-vote": [MAIN + "btn_vote.gif", None, (5, 3, 50, 17)],
    "button-result": [MAIN + "btn_view_result.gif", None, (5, 3, 50, 17)],
    # the other pages
    "column": [SUB + "bg_container1_20090604.gif", (0, 0, 960, 1400)],
    "aside": ["flash/sub_navi.swf#75", None, (4, 8, 150, 44, 1)], "aside-on": "flash/sub_navi.swf#11",
    "help": [SUB + "banner_left_20081202.gif", None, (48, 9, 150, 53)],
    "guide": ["banner_img/banner_sub_right.gif", None, (58, 38, 134, 52)], "path-dot": SUB + "bu_history.gif", "tabs": SUB + "bg_sub_tab.gif",
    "tab-i": [SUB + "tab_sub_free.gif", None, (22, 32, 82, 49), (22, 86, 82, 103)],
    "tab-j": [SUB + "tab_sub_best.gif", None, (23, 32, 62, 49), (23, 86, 62, 103)],
    "tab-t": [SUB + "tab_sub_findfrd_n2.gif", None, (17, 32, 66, 49), (17, 86, 66, 103)],
    "tab-l": [SUB + "tab_myinfo03.gif", None, (17, 32, 66, 49), (17, 86, 66, 103)],
    "bar": SUB + "bg_h4.gif", "box": SUB + "bg_my_multirank.gif", "box-items": SUB + "bg_item_top.gif",
    "podium": SUB + "bg_rank.gif", "place-1": [SUB + "tx_rank1.gif", (0, 0, 19, 33)], "place-2": [SUB + "tx_rank2.gif", (0, 0, 21, 33)],
    "place-3": [SUB + "tx_rank3.gif", (0, 0, 21, 33)], "grade-name": SUB + "bg_grade_rank.gif",
    "head": SUB + "bg_rank_table.gif", "head-line": SUB + "bg_bar_ranktable.gif", "head-guide": SUB + "bg_tip_menu.gif",
    "choice": [SCHOOL + "tab_school1_on.gif", None, (10, 3, 53, 19)], "period": [SCHOOL + "ico_date.gif", None, (7, 3, 35, 17)],
    "cup-1": SCHOOL + "img_grade_school01.gif", "cup-2": SCHOOL + "img_grade_school02.gif", "cup-3": SCHOOL + "img_grade_school03.gif",
    "view": [SCHOOL + "btn_myschool_rank.gif", None, (14, 4, 85, 17)], "school": SCHOOL + "bg_school_info2.gif",
    **{f"step-{at}": SCHOOL + f"ranking_thumb_0{at}.gif" for at in range(1, 6)},
    "button": [SUB + "btn_close.gif", None, (5, 4, 56, 21)], "button-small": [SUB + "btn_item_buy.gif", None, (3, 2, 46, 16)],
    "button-green": [SUB + "btn_vote.gif", None, (5, 4, 56, 21)], "button-search": [SUB + "btn_search.gif", None, (4, 3, 31, 18)],
    "q": SUB + "ico_q.gif", "a": SUB + "ico_a.gif", "topic": SUB + "bg_poll_theme.gif", "topic-in": SUB + "bg_poll_in.gif",
    "open": [SUB + "ico_ing.gif", None, (4, 2, 34, 15)], "ended": [SUB + "ico_end.gif", None, (4, 2, 34, 15)],
    "label": [SUB + "ico_term.gif", None, (3, 2, 23, 13)],
    "goods": SUB + "bg_item_tab.gif", "needs": SUB + "bg_system_requirement.gif", "tip": SUB + "tit_tip.gif",
    "download": [SUB + "btn_dow_drivers.gif", None, (30, 18, 90, 27)], "directx": SUB + "btn_down_direct.gif",
    "keyboard": SUB + "img_keyboard2.jpg", "popup": SUB + "bg_myinfo.gif",
    **{f"bar-{at}": SUB + f"ico_num_mode{at}.gif" for at in range(1, 10)},
    **{f"key-{name}": [SUB + f"img_key_{file}.gif", None, words] for name, file, words in (
        ("drop", "space", (30, 4, 100, 22)), ("hold", "shift", (5, 5, 50, 21)), ("turn", "ctrl", (5, 5, 38, 21)),
        ("item", "tab", (4, 5, 32, 21)), ("ghost", "g", (4, 5, 21, 21)), ("move", "left", (4, 5, 21, 21)))},
}
# Pictures of one size in a row: a medal for each of the 26 grades
ROWS = {"medals": [SUB + f"img_grade{at:02}.gif" for at in range(1, 27)],
        "medals-sky": [SUB + f"ico_grade_sky{at:02}.gif" for at in range(1, 27)],
        "medals-blue": [SUB + f"ico_grade_blue{at}.gif" for at in range(1, 27)]}
# The falling pieces, by the numbers of their pictures in the Flash file; stack.js of tet-site names them in this order
BLOCKS = [134, 137, 195, 140, 158, 162, 165, 143, 168, 185, 189, 146, 149, 179, 182, 152, 174, 155, 171]
CELL = 28


def write_pieces(kept: Path, out: Path) -> None:
    """Writes every piece into the folder out. What had to be fetched stays in the folder kept."""
    flash = {}

    def source(name: str) -> Image.Image:
        file, _, number = name.partition("#")
        data = fetch(file, kept)
        if not number:
            return Image.open(io.BytesIO(data)).convert("RGBA")
        if file not in flash:
            flash[file] = pictures_in(data)
        return flash[file][int(number)]

    pieces = {name: cut(source, recipe) for name, recipe in PIECES.items()}
    for name, files in ROWS.items():
        pieces[name] = row([source(file) for file in files])
    pieces["blocks-site"] = row([source(f"flash/m_navi.swf#{at}") for at in BLOCKS], (4 * CELL, 4 * CELL))
    for name, image in pieces.items():
        image.save(out / f"{name}.webp", lossless=True)


def fetch(file: str, kept: Path) -> bytes:
    path = kept / file
    if not path.is_file():
        with urllib.request.urlopen(SERVER + file, timeout=30) as answer:
            data = answer.read()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        time.sleep(0.1)                     # it is somebody else's server
    return path.read_bytes()


def cut(source, recipe) -> Image.Image:
    name, part, *words = [recipe, None] if isinstance(recipe, str) else recipe
    image = source(name)
    image = image.crop(part or (0, 0, *image.size))
    for box in words:
        wipe(image, box)
    return image


def wipe(image: Image.Image, box: tuple[int, ...]) -> None:
    """Takes words out of a picture: each line goes over from what is left of them to what is right. With a fifth number
    the line above them goes down instead, one dot to the left each time, as the light on the large pictures does."""
    left, top, right, bottom, *slanted = box
    if slanted:
        for y in range(top, bottom):
            image.paste(image.crop((left + 1, y - 1, right + 1, y)), (left, y))
        return
    ends = Image.new("RGBA", (2, bottom - top))
    ends.paste(image.crop((left - 1, top, left, bottom)), (0, 0))
    ends.paste(image.crop((right, top, right + 1, bottom)), (1, 0))
    wide = right - left
    image.paste(ends.resize((wide, bottom - top), Image.Resampling.BILINEAR, (0.5, 0, 1.5, bottom - top)), (left, top))


def row(images: list[Image.Image], size: tuple[int, int] | None = None) -> Image.Image:
    wide, high = size or images[0].size
    result = Image.new("RGBA", (wide * len(images), high))
    for at, image in enumerate(images):
        result.paste(image, (at * wide, 0))
    return result


def pictures_in(data: bytes) -> dict[int, Image.Image]:
    """The pictures in a Flash file, by their numbers."""
    body = zlib.decompress(data[8:]) if data[:3] == b"CWS" else data[8:]
    at = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4          # behind the size of the stage and its speed
    pictures = {}
    while at < len(body):
        head, = struct.unpack_from("<H", body, at)
        at += 2
        kind, size = head >> 6, head & 63
        if size == 63:
            size, = struct.unpack_from("<I", body, at)
            at += 4
        if kind in (21, 35):
            number, image = photo(body[at:at + size], kind == 35)
            pictures[number] = image
        elif kind in (20, 36):
            number, image = picture(body[at:at + size], kind == 36)
            pictures[number] = image
        at += size
    return pictures


def photo(data: bytes, alpha: bool) -> tuple[int, Image.Image]:
    """A JPEG, and with alpha how much of each dot is seen."""
    start = 6 if alpha else 2
    end = start + struct.unpack_from("<I", data, 2)[0] if alpha else len(data)
    image = Image.open(io.BytesIO(data[start:end].removeprefix(b"\xff\xd9\xff\xd8"))).convert("RGBA")
    if alpha:
        image.putalpha(Image.frombytes("L", image.size, zlib.decompress(data[end:])))
    return struct.unpack_from("<H", data)[0], image


def picture(data: bytes, alpha: bool) -> tuple[int, Image.Image]:
    number, form, wide, high = struct.unpack_from("<HBHH", data)
    if form == 3:                                       # a list of colours, and a byte for each dot
        colours, size = data[7] + 1, 4 if alpha else 3
        raw = zlib.decompress(data[8:])
        image = Image.frombytes("P", (wide, high), raw[colours * size:], "raw", "P", (wide + 3) & ~3)
        image.putpalette(raw[:colours * size], "RGBA" if alpha else "RGB")
        return number, image.convert("RGBA")
    a, r, g, b = Image.frombytes("RGBA", (wide, high), zlib.decompress(data[7:])).split()
    return number, Image.merge("RGBA", (r, g, b, a if alpha else Image.new("L", a.size, 255)))
