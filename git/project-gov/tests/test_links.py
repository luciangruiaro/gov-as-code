"""The Markdown keeps its promises: a link leads to a file and a heading that exist, and a command to a script that exists.

In a project these checks read this repository, and skip what leaves it: a pipeline has no shared drive and no clones
beside it. In the skeleton they read everything: the drive's template, the sample product and the docs too.
"""
from __future__ import annotations

import re
import unittest
from functools import cache
from pathlib import Path
from urllib.parse import unquote

from support import ROOT, SKELETON, files

TOP = SKELETON or ROOT
FENCE = re.compile(r"^( *)```.*?^\1```", re.MULTILINE | re.DOTALL)
LINK = re.compile(r"\]\((?:<([^>]+)>|([^)\s]+))(?:\s+\"[^\"]*\")?\)|\b(?:href|src|srcset)=\"([^\"]+)\"")
DATED = re.compile(r"\d{4}-\d{2}")  # a dated page is a record of its day: a script it names may be gone since
SCRIPT = re.compile(r"\bpy -3(?:\.\d+)? ((?:[\w-]+/)*[\w-]+\.py)\b")


def pages() -> list[Path]:
    """Every Markdown page but the PRD's mirror, which is the client's own text."""
    return [p for p in files(TOP, ".md") if p.parent != ROOT / "prd" or p.name == "README.md"]


@cache
def anchors(page: Path) -> set[str]:
    """The addresses GitHub gives a page's headings, and the ids the page sets itself."""
    text, found = FENCE.sub("", page.read_text(encoding="utf-8")), {}
    for heading in re.findall(r"^#{1,6} +(.+?) *$", text, re.MULTILINE):
        plain = re.sub(r"\[([^\]]*)\]\([^)]*\)|[`*]", lambda m: m[1] or "", heading).lower()
        slug = re.sub(r"[^\w\- ]", "", plain).replace(" ", "-")
        found[slug] = found.get(slug, -1) + 1
        if found[slug]:
            found[f"{slug}-{found[slug]}"] = 0
    return set(found) | set(re.findall(r"\b(?:id|name)=\"([^\"]+)\"", text))


class Links(unittest.TestCase):
    def test_every_link_leads_somewhere(self):
        for page in pages():
            text = re.sub(r"`[^`\n]*`", "", FENCE.sub("", page.read_text(encoding="utf-8")))
            for link in ("".join(m) for m in LINK.findall(text)):
                path, _, heading = unquote(link).partition("#")
                target = (page.parent / path).resolve() if path else page
                if re.match(r"[a-z]+:", link) or not target.is_relative_to(TOP):
                    continue
                with self.subTest(page=page.relative_to(TOP).as_posix(), link=link):
                    self.assertTrue(target.exists(), "no such file")
                    if heading and target.suffix == ".md":
                        self.assertIn(heading, anchors(target), "no such heading")

    def test_every_script_a_page_tells_you_to_run_exists(self):
        for page in (p for p in pages() if not DATED.search(p.relative_to(TOP).as_posix())):
            for script in set(SCRIPT.findall(page.read_text(encoding="utf-8"))):
                with self.subTest(page=page.relative_to(TOP).as_posix(), script=script):
                    self.assertTrue(any((folder / script).is_file() for folder in (page.parent, ROOT, TOP)))


if __name__ == "__main__":
    unittest.main()
