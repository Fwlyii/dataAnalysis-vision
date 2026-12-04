"""Convert Fandol outlines to TrueType while retaining the source font metrics."""

from copy import copy
import subprocess
import sys
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont


FACES = (
    "FandolSong-Regular", "FandolSong-Bold",
    "FandolHei-Regular", "FandolHei-Bold",
    "FandolFang-Regular", "FandolKai-Regular",
)


def convert(face, destination):
    source = subprocess.check_output(["kpsewhich", face + ".otf"], text=True).strip()
    with TTFont(source) as font:
        glyph_set = font.getGlyphSet()
        glyph_order = font.getGlyphOrder()
        metrics = dict(font["hmtx"].metrics)
        glyphs = {}
        for name in glyph_order:
            pen = TTGlyphPen(None)
            glyph_set[name].draw(Cu2QuPen(pen, max_err=1, reverse_direction=True))
            glyphs[name] = pen.glyph()

        # Distinct glyph IDs keep the middle dots distinct in PDF text extraction.
        cmap = font.getBestCmap()
        shared = cmap.get(0x00B7)
        for codepoint in (0x2022, 0x30FB):
            if shared is None or cmap.get(codepoint) != shared:
                continue
            alternate = f"reportUni{codepoint:04X}"
            glyph_order.append(alternate)
            glyphs[alternate] = copy(glyphs[shared])
            metrics[alternate] = metrics[shared]
            for table in font["cmap"].tables:
                if table.isUnicode() and codepoint in table.cmap:
                    table.cmap[codepoint] = alternate
            if "vmtx" in font:
                font["vmtx"].metrics[alternate] = font["vmtx"].metrics[shared]

        del font["CFF "]
        del font["VORG"]
        font.sfntVersion = "\x00\x01\x00\x00"
        builder = FontBuilder(font=font)
        builder.isTTF = True
        builder.setupGlyphOrder(glyph_order)
        builder.setupGlyf(glyphs)
        builder.setupMaxp()
        font["hmtx"].metrics = metrics
        font["post"].formatType = 3.0
        for name in font["name"].names:
            if name.nameID in (1, 3, 4, 6, 16):
                label = name.toUnicode()
                suffix = "PDF" if name.nameID in (3, 6) else " PDF"
                name.string = (label + suffix).encode(name.getEncoding())
        font.save(destination / (face + ".ttf"))


def main():
    destination = Path(sys.argv[1])
    destination.mkdir(parents=True, exist_ok=True)
    for face in FACES:
        convert(face, destination)


if __name__ == "__main__":
    main()
