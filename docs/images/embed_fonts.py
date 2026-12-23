"""Embed in a drawing the letters it uses, so that it looks the same on every machine.

Run it from the repository's root after you change the words in a drawing:
  py -3.12 -m pip install fonttools brotli
  py -3.12 docs/images/embed_fonts.py judge two-layers    # or no name, for every drawing
  py -3.12 docs/images/embed_fonts.py --check             # names the drawings that lack a letter; changes nothing

A drawing carries its own cut of the UI kit's fonts, with only the characters it sets: a letter that isn't in the cut
shows in the reader's default font. The script rewrites the drawing's @font-face rules and nothing else.
"""
from __future__ import annotations

import argparse
import base64
import io
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

IMAGES = Path(__file__).resolve().parent
KIT = IMAGES.parents[1] / "git" / "project-gov" / "resources" / "ui-kit" / "fonts.css"
SVG = "{http://www.w3.org/2000/svg}"
FACE = re.compile(r"@font-face\s*\{\s*font-family:\s*'([^']+)';[^}]*?font-weight:\s*(\d+);[^}]*?base64,([\w+/=]+)[^}]*\}")
OWN_FACE = re.compile(r"^ *@font-face \{.*\}\n", re.MULTILINE)  # in a drawing, one rule to a line
Face = tuple[str, int]  # a font's family and weight


def fonts(css: str) -> dict[Face, TTFont]:
    return {(family, int(weight)): TTFont(io.BytesIO(base64.b64decode(data))) for family, weight, data in FACE.findall(css)}


def letters(svg: str) -> dict[Face, set[str]]:
    """The characters a drawing sets, by font. An element's weight and family come from its class, else its parent."""
    root = ET.fromstring(svg)
    rules = dict(re.findall(r"^\s*\.([\w-]+) \{([^}]*)\}", root.findtext(f"{SVG}style") or "", re.MULTILINE))
    used: dict[Face, set[str]] = {}

    def read(element: ET.Element, family: str, weight: int, in_text: bool) -> None:
        weight = int(element.get("font-weight", weight))
        for rule in (rules.get(name, "") for name in element.get("class", "").split()):
            family = "Roboto Mono" if "Roboto Mono" in rule else family
            weight = int(own[1]) if (own := re.search(r"font-weight:\s*(\d+)", rule)) else weight
        in_text = in_text or element.tag == f"{SVG}text"
        if in_text:
            face = (family, 400 if family == "Roboto Mono" else weight)
            text = (element.text or "") + "".join(child.tail or "" for child in element)
            used.setdefault(face, set()).update(c for c in text if not c.isspace())
        for child in element:
            read(child, family, weight, in_text)

    read(root, "Roboto", 400, False)
    return {face: found for face, found in used.items() if found}


def lacking(svg: str, kit: dict[Face, TTFont]) -> str:
    """The characters that the kit's fonts have and the drawing's own cut of them doesn't."""
    own = fonts(svg)
    return "".join(sorted({c for face, used in letters(svg).items() for c in used
                           if ord(c) in kit[face].getBestCmap()
                           and (face not in own or ord(c) not in own[face].getBestCmap())}))


def cut(font: TTFont, text: str) -> str:
    """A copy of a font with only these characters, as base64."""
    whole, small = io.BytesIO(), io.BytesIO()
    font.save(whole)
    font = TTFont(whole)
    options = subset.Options(hinting=False, notdef_outline=True, name_IDs=[], layout_features=["kern", "liga", "ccmp", "mark"])
    cutter = subset.Subsetter(options)
    cutter.populate(text=text)
    cutter.subset(font)
    font.flavor = "woff2"
    font.save(small)
    return base64.b64encode(small.getvalue()).decode()


def embed(svg: str, kit: dict[Face, TTFont]) -> str:
    """The drawing with its @font-face rules written again."""
    rules = [f"    @font-face {{ font-family: '{family}'; font-weight: {weight}; "
             f"src: url(data:font/woff2;base64,{cut(kit[family, weight], ''.join(sorted(used)) + ' ')}) format('woff2'); }}\n"
             for (family, weight), used in sorted(letters(svg).items())]
    first = OWN_FACE.search(svg)
    at = first.start() if first else svg.index("  </style>")
    bare = OWN_FACE.sub("", svg)
    return bare[:at] + "".join(rules) + bare[at:]


def main() -> int:
    p = argparse.ArgumentParser(description="Embed in each drawing the letters it uses.")
    p.add_argument("names", nargs="*", metavar="NAME", help="drawings in docs/images, without .svg (default: all)")
    p.add_argument("--check", action="store_true", help="name the drawings that lack a letter; exit 1 if any does")
    args = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    kit, short = fonts(KIT.read_text(encoding="utf-8")), False
    for path in [IMAGES / f"{name}.svg" for name in args.names] or sorted(IMAGES.glob("*.svg")):
        svg = path.read_text(encoding="utf-8")
        gone = lacking(svg, kit)
        if args.check:
            short = short or bool(gone)
            if gone:
                print(f"{path.name}: lacks {gone}")
        else:
            path.write_text(embed(svg, kit), encoding="utf-8", newline="\n")
            print(f"{path.name}: embedded" + (f", adding {gone}" if gone else ""))
    return int(short)


if __name__ == "__main__":
    sys.exit(main())
