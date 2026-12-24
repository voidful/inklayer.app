#!/usr/bin/env python3
"""Subsets the heading fonts to the characters the headings use.

    python3 build.py … && python3 fonts.py path/to/NotoSerifTC[wght].ttf path/to/SourceSerif4[opsz,wght].ttf && python3 build.py …

Run it when build.py reports heading characters that the fonts lack. The site
serves its own fonts, so a visit makes no request to a font service. Needs
fonttools and brotli. Both fonts are under the SIL Open Font License
(assets/fonts/OFL.txt).
"""

import sys

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from build import FONTS, heading_characters

LATIN = "".join(map(chr, range(0x20, 0x7F))) + "·–—‘’“”…→©"


def write(source: str, name: str, axes: dict, text: str) -> None:
    font = instantiateVariableFont(TTFont(source), axes)
    options = subset.Options(flavor="woff2", layout_features=["kern", "liga", "palt"])
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=text)
    subsetter.subset(font)
    subset.save_font(font, str(FONTS / name), options)


if __name__ == "__main__":
    FONTS.mkdir(parents=True, exist_ok=True)
    han = "".join(sorted(ch for ch in heading_characters() if ord(ch) >= 0x2E80))
    write(sys.argv[1], "serif-tc.woff2", {"wght": 600}, han)
    write(sys.argv[2], "serif-latin.woff2", {"wght": 600, "opsz": 40}, LATIN)
    (FONTS / "serif-tc.txt").write_text(han + "\n", encoding="utf-8")
