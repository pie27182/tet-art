"""What convert.py makes of a season, and how website.py cuts a picture. The rest needs the game: compare the page with Tet4.exe."""
import io
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

import convert
import website


class SeasonTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.game = self.pictures("game", {"Tet4/Back.png": (20, 10), "Tet4/Poster.PNG": (5, 5)})

    def pictures(self, name: str, sizes: dict[str, tuple[int, int]]) -> dict[str, Path]:
        for file, size in sizes.items():
            path = self.folder / name / file
            path.parent.mkdir(parents=True, exist_ok=True)
            Image.new("RGB", size).save(path)
        return convert.files_in(self.folder / name)

    def test_a_season_that_fits(self):
        (self.folder / "winter").mkdir()
        (self.folder / "winter/README.md").write_text("Snow.")
        season = self.pictures("winter", {"tet4/back.PNG": (20, 10)})
        self.assertEqual(list(season), ["tet4/back.png"])
        self.assertEqual(convert.misfits(season, self.game), [])

    def test_what_does_not_fit(self):
        season = self.pictures("summer", {"Tet4/Back.png": (20, 11), "Tet4/other.png": (1, 1)})
        size, name = convert.misfits(season, self.game)
        self.assertRegex(size, "Back.png: 20x11, and the game's has 20x10$")
        self.assertRegex(name, "other.png: the game has no such file$")

    def test_posters(self):
        self.assertEqual(convert.read_posters(
            "; what they do\n[BANNER_SHOP]\nMETHOD=3\nVALUE=PD0TT30024\n"
            "[BANNER_MYITEM]\nMETHOD=1\nVALUE=https://example.org/?a=%20b;c\n"),
            {"shop": [3, "PD0TT30024"], "myitem": [1, "https://example.org/?a=%20b;c"]})
        self.assertEqual(convert.read_posters(""), {"shop": [0, ""], "myitem": [0, ""]})

    def test_our_seasons_keep_to_names_that_the_game_has(self):
        for season in (Path(convert.__file__).parent / "seasons").iterdir():
            for name in convert.files_in(season) if season.is_dir() else ():
                self.assertTrue(name.startswith("tet4/"), name)


@unittest.skipUnless(convert.english, "needs tet-launch")
class EnglishTest(unittest.TestCase):
    def test_a_picture_with_words(self):
        image = Image.new("RGBA", (600, 63), "navy")
        image.paste("yellow", (30, 20, 100, 34))
        file = io.BytesIO()
        image.save(file, "PNG")
        with tempfile.TemporaryDirectory() as folder:
            game = {name: Path(folder) / name.rpartition("/")[2] for name in (
                "tet4/images/btn_start.png", "tet4/images/nothing.png", convert.GOODS)}
            for path in game.values():
                path.write_bytes(file.getvalue() if path.suffix == ".png" else b"<Shop/>")
            pictures = {name: file.getvalue() for name in game if name.endswith(".png")}
            with ThreadPoolExecutor() as pool:
                new = convert.english_pictures(list(pictures), game, pictures, pool)
        self.assertEqual(list(new), ["english/tet4/images/btn_start.png"])
        self.assertEqual(Image.open(io.BytesIO(*new.values())).size, image.size)


class WebsiteTest(unittest.TestCase):
    def test_words_are_taken_out(self):
        image = Image.new("RGBA", (8, 4), "red")
        image.paste("white", (2, 1, 5, 3))
        website.wipe(image, (2, 1, 5, 3))
        self.assertEqual(image.getcolors(), [(32, (255, 0, 0, 255))])

    def test_slanted_light_stays(self):
        light = Image.new("RGBA", (8, 4))
        light.putdata([(255, 255, 255, 255) if x + y < 6 else (0, 0, 0, 255) for y in range(4) for x in range(8)])
        image = light.copy()
        image.paste("red", (1, 1, 7, 4))
        website.wipe(image, (1, 1, 7, 4, 1))
        self.assertEqual(image.tobytes(), light.tobytes())

    def test_a_file_that_is_there_is_not_fetched(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.gif").write_bytes(b"picture")
            self.assertEqual(website.fetch("a.gif", Path(folder)), b"picture")


if __name__ == "__main__":
    unittest.main()
