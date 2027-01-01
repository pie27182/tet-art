"""What convert.py makes of a season. The rest needs the game: compare the page with Tet4.exe."""
import tempfile
import unittest
from pathlib import Path

from PIL import Image

import convert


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


if __name__ == "__main__":
    unittest.main()
