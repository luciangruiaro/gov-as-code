"""The skeleton's own docs: every drawing has words, a place and the kit's colours, and the demos run from disk.

Skeleton only: the bootstrap leaves this file and the docs/ it reads out of every new project."""
from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

from support import ROOT, SKELETON, files, load_script

IMAGES, DEMOS = SKELETON / "docs" / "images", SKELETON / "docs" / "demos"
DRAWINGS = sorted(IMAGES.glob("*.svg"))
PAGES = {p: p.read_text(encoding="utf-8") for p in (*files(SKELETON / "docs", ".md"), *SKELETON.glob("*.md"))}
PICTURE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)|(<img [^>]*>)")
HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
NETWORK = re.compile(r"""(?:\ssrc=|url\(|@import|fetch\(|import\(|<link[^>]+href=)\s*["']?(?:https?:)?//""")


class Drawings(unittest.TestCase):
    def test_each_has_a_title_and_a_description(self):
        for path in DRAWINGS:
            with self.subTest(drawing=path.name):
                root, svg = ET.parse(path).getroot(), "{http://www.w3.org/2000/svg}"
                self.assertTrue(root.findtext(f"{svg}title") and root.findtext(f"{svg}desc"))

    def test_each_picture_is_on_a_page_and_each_drawing_in_the_gallery(self):
        text, gallery = "".join(PAGES.values()), (DEMOS / "index.html").read_text(encoding="utf-8")
        for path in (*DRAWINGS, *IMAGES.glob("*.webp")):
            with self.subTest(picture=path.name):
                self.assertIn(f"images/{path.name}", text)
                self.assertTrue(path.suffix != ".svg" or f"images/{path.name}" in gallery)

    def test_each_takes_its_colours_from_the_kit(self):
        kit = set(HEX.findall((ROOT / "resources" / "ui-kit" / "lgro-ui.css").read_text(encoding="utf-8")))
        for path in DRAWINGS:
            with self.subTest(drawing=path.name):
                used = HEX.findall(re.sub(r"base64,[\w+/=]+|url\(#[^)]*\)", "", path.read_text(encoding="utf-8")))
                self.assertEqual(sorted({c.lower() for c in used} - kit), [])

    @unittest.skipUnless(importlib.util.find_spec("fontTools") and importlib.util.find_spec("brotli"),
                         "needs fonttools and brotli")
    def test_each_embeds_the_letters_it_uses(self):
        script = load_script("../../docs/images/embed_fonts.py", "embed_fonts")
        kit = script.fonts(script.KIT.read_text(encoding="utf-8"))
        for path in DRAWINGS:
            with self.subTest(drawing=path.name):
                self.assertEqual(script.lacking(path.read_text(encoding="utf-8"), kit), "", "run docs/images/embed_fonts.py")


class Pages(unittest.TestCase):
    def test_every_picture_says_what_it_shows(self):
        for page, text in PAGES.items():
            for alt, source, tag in PICTURE.findall(text):
                with self.subTest(page=page.name, picture=source or tag):
                    self.assertTrue(alt or re.search(r'\balt="[^"]+"', tag))

    def test_the_demos_need_no_network(self):
        for path in (*files(DEMOS, ".html", ".js", ".css"), *DRAWINGS):
            with self.subTest(file=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), NETWORK)

    def test_every_page_the_map_names_exists(self):
        named = re.findall(r"\bpage: '([^']+)'", (DEMOS / "governance-map-data.js").read_text(encoding="utf-8"))
        self.assertTrue(named)
        self.assertEqual([page for page in named if not (SKELETON / page).exists()], [])

    def test_the_generated_pages_are_current(self):
        run = subprocess.run([sys.executable, ROOT / "tools" / "workspace" / "index.py", "--check"],
                             capture_output=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stdout)


if __name__ == "__main__":
    unittest.main()
