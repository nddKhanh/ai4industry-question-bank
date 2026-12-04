"""Render every page of the textbook PDF to work/pages/pNNN.png (grayscale, 100 dpi)."""
import pathlib

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "work" / "pages"

OUT.mkdir(parents=True, exist_ok=True)
doc = pymupdf.open(ROOT / "Data-AI4I-Hackathon.pdf")
for i, page in enumerate(doc, 1):
    page.get_pixmap(dpi=100, colorspace=pymupdf.csGRAY).save(OUT / f"p{i:03d}.png")
print(f"{len(doc)} pages -> {OUT}")
