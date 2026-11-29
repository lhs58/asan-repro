#!/usr/bin/env python3
"""Give the generated deck a real preview thumbnail.

python-pptx writes no `docProps/thumbnail.jpeg`, so Windows Explorer shows the
generic blank-page icon instead of the title slide. PowerPoint-saved files always
carry one. This script draws the title slide from the same coordinates the deck
uses (inches * 96 px), then injects it into the package the way PowerPoint does:

    docProps/thumbnail.jpeg
    [Content_Types].xml   -> Default Extension="jpeg"
    _rels/.rels           -> relationship type .../metadata/thumbnail

    python add_thumbnail.py presentation/slides-slim.pptx
"""

from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DPI = 96
W, H = 1280, 721
NAVY = (0x12, 0x30, 0x5C)
GREY = (0x6F, 0x6F, 0x6F)
INK = (0x1F, 0x1F, 0x1F)

FONT_CANDIDATES = {
    "regular": ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"],
    "bold": ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"],
}


def load(kind: str, size_px: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES[kind]:
        if Path(path).is_file():
            return ImageFont.truetype(path, size_px)
    return ImageFont.load_default()


def draw_title_slide() -> Image.Image:
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    def at(x_in: float, y_in: float, s: str, pt: float, colour, bold=False):
        font = load("bold" if bold else "regular", max(10, int(pt * DPI / 72)))
        d.text((x_in * DPI, y_in * DPI), s, font=font, fill=colour)

    at(0.95, 1.85, "Reproducing AddressSanitizer", 44, NAVY, bold=True)
    at(0.95, 3.00, "A Fast Address Sanity Checker, USENIX ATC 2012", 19, INK)
    at(0.95, 3.40, "Five workloads, 270 runs. Does the 73 % figure still hold?", 19, INK)
    at(0.95, 5.55, "Pan Haodong, Zhang Qixun, Li Haisheng, Qi Sihao", 13, GREY)
    at(0.95, 5.82, "1240010383, 1240006904, 1240009615, 1240012742", 13, GREY)
    at(0.95, 6.09, "github.com/lhs58/asan-repro", 13, GREY)
    at(11.7, 6.95, "1 / 8", 10.5, GREY)
    return img


CONTENT_TYPES = "[Content_Types].xml"
RELS = "_rels/.rels"
THUMB = "docProps/thumbnail.jpeg"
REL_TYPE = "http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"


def inject(pptx: Path, thumb_png: Path) -> None:
    tmp_png = pptx.with_suffix(".thumb.png")
    draw_title_slide().save(tmp_png, "PNG")
    # PowerPoint stores the preview as JPEG; quality 90 keeps it a few tens of kB
    Image.open(tmp_png).convert("RGB").save(thumb_png, "JPEG", quality=90)

    staging = pptx.with_suffix(".rebuild.zip")
    with zipfile.ZipFile(pptx) as src, zipfile.ZipFile(staging, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            if item.filename == THUMB:
                continue  # 我们最后统一写入一条，避免重复条目
            data = src.read(item.filename)
            if item.filename == CONTENT_TYPES:
                text = data.decode("utf-8")
                if 'Extension="jpeg"' not in text:
                    text = text.replace(
                        "<Types ",
                        '<Types ', 1
                    ).replace(
                        ">",
                        '><Default Extension="jpeg" ContentType="image/jpeg"/>',
                        1,
                    )
                data = text.encode("utf-8")
            elif item.filename == RELS:
                text = data.decode("utf-8")
                if "metadata/thumbnail" not in text:
                    text = text.replace(
                        "</Relationships>",
                        f'<Relationship Id="rIdThumbnail" Type="{REL_TYPE}" '
                        f'Target="{THUMB}"/></Relationships>',
                    )
                data = text.encode("utf-8")
            dst.writestr(item, data)
        dst.write(thumb_png, THUMB)

    shutil.move(staging, pptx)
    tmp_png.unlink(missing_ok=True)


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("usage: python add_thumbnail.py <deck.pptx>")
    pptx = Path(sys.argv[1]).resolve()
    if not pptx.is_file():
        sys.exit(f"not found: {pptx}")
    thumb = pptx.with_name("thumbnail.jpg")
    inject(pptx, thumb)
    with zipfile.ZipFile(pptx) as z:
        names = z.namelist()
        ok = THUMB in names
        size = z.getinfo(THUMB).file_size if ok else 0
    print(f"{pptx.name}: thumbnail embedded = {ok}, {size} bytes")
    print(f"preview written to {thumb} (open it to check the drawing)")


if __name__ == "__main__":
    main()
