"""resources/ui-kit/: the brand is plug and play.

Pages take every value from the kit's --lg-* tokens, so replacing the kit's two files rebrands them all. These checks
name what a new brand is missing: a token some page uses, a dark theme that isn't set both ways, a font that needs the
network. They also stop a page from setting a colour of its own.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

from support import ROOT

KIT = ROOT / "resources" / "ui-kit"
STYLESHEET, FONTS = KIT / "lgro-ui.css", KIT / "fonts.css"
SUFFIXES = {".html", ".css", ".js", ".jsx"}
LOCAL = {".claude", ".agents", ".gitnexus", "graphify-out", "node_modules", "dist", "local"}
USE = re.compile(r"var\(\s*(--lg-[\w-]+)")
DEFINITION = re.compile(r"(--lg-[\w-]+)\s*:")
HEX = re.compile(r"#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b(?=[^{}<>]*[;}\"'])")


def folders() -> list[Path]:
    """This repository, and in the skeleton also the docs and the sample app that wear the same kit."""
    in_skeleton = (ROOT / "tools" / "workspace" / "new_project.py").is_file()
    return [ROOT] + ([ROOT.parents[1] / "docs", ROOT.parent / "project-fe"] if in_skeleton else [])


def pages() -> list[Path]:
    return [p for folder in folders() for p in sorted(folder.rglob("*"))
            if p.suffix in SUFFIXES and p.name not in (STYLESHEET.name, FONTS.name)
            and not LOCAL & set(p.relative_to(folder).parts)]


def dark_blocks(css: str) -> list[dict[str, str]]:
    """The tokens each dark block sets: under the system's preference, and under the reader's own choice."""
    return [dict(re.findall(r"(--lg-[\w-]+):\s*([^;]+);", block))
            for block in re.findall(r":root(?::not\(\[data-theme=\"light\"\]\)|\[data-theme=\"dark\"\])\s*\{([^}]*)\}", css)]


class Brand(unittest.TestCase):
    def test_every_token_a_page_uses_is_in_the_kit(self):
        kit = set(DEFINITION.findall(STYLESHEET.read_text(encoding="utf-8")))
        self.assertTrue(pages(), "no page to check: resources/ui-kit/preview.html at least should be there")
        for page in pages():
            text = page.read_text(encoding="utf-8")
            with self.subTest(page=page.name):
                self.assertEqual(sorted(set(USE.findall(text)) - kit - set(DEFINITION.findall(text))), [])

    def test_no_page_sets_a_colour_of_its_own(self):
        for page in pages():
            with self.subTest(page=page.name):
                self.assertEqual(HEX.findall(page.read_text(encoding="utf-8")), [], "use a --lg-* token instead")

    def test_the_dark_theme_is_set_both_ways(self):
        by_system, by_choice = dark_blocks(STYLESHEET.read_text(encoding="utf-8"))
        self.assertIn("--lg-accent", by_system)
        self.assertEqual(by_system, by_choice)

    def test_the_kit_needs_no_network(self):
        for path in (STYLESHEET, FONTS):
            with self.subTest(file=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"@import|url\(\s*['\"]?(?:https?:)?//")


if __name__ == "__main__":
    unittest.main()
