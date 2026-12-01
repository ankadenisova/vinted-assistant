#!/usr/bin/env python3
"""Stamp a small black note (item and price) onto a free area of a shipping label PDF.

Usage: python3 label_note.py label.pdf "Green boots · 6 €" --x 40 --y 60 [--page 1] [--size 9] [--preview]
Writes <name>-with-note.pdf next to the original; the original stays untouched.
Coordinates are PDF points from the bottom-left corner. Check the preview before printing.
"""
import argparse
import io
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import black
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONTS = ['/System/Library/Fonts/Supplemental/Arial Unicode.ttf',
         '/System/Library/Fonts/Supplemental/Arial.ttf',
         '/Library/Fonts/Arial Unicode.ttf']


def font_name():
    for path in FONTS:
        if Path(path).exists():
            pdfmetrics.registerFont(TTFont('NoteFont', path))
            return 'NoteFont'
    return 'Helvetica'  # Latin only


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf', type=Path)
    ap.add_argument('text')
    ap.add_argument('--x', type=float, required=True)
    ap.add_argument('--y', type=float, required=True)
    ap.add_argument('--page', type=int, default=1)
    ap.add_argument('--size', type=float, default=9)
    ap.add_argument('--preview', action='store_true', help='also save a PNG preview (needs pdftoppm or sips)')
    args = ap.parse_args()

    reader = PdfReader(str(args.pdf))
    writer = PdfWriter()
    for i, page in enumerate(reader.pages, start=1):
        if i == args.page:
            box = page.mediabox
            buf = io.BytesIO()
            c = canvas.Canvas(buf, pagesize=(float(box.width), float(box.height)))
            c.setFillColor(black)
            c.setFont(font_name(), args.size)
            c.drawString(args.x, args.y, args.text)
            c.save()
            buf.seek(0)
            page.merge_page(PdfReader(buf).pages[0])
        writer.add_page(page)
    out = args.pdf.with_name(args.pdf.stem + '-with-note.pdf')
    with open(out, 'wb') as f:
        writer.write(f)
    print(out)
    if args.preview:
        import shutil, subprocess
        png = out.with_suffix('.png')
        if shutil.which('sips'):
            subprocess.run(['sips', '-s', 'format', 'png', str(out), '--out', str(png)], check=False, capture_output=True)
        elif shutil.which('pdftoppm'):
            subprocess.run(['pdftoppm', '-png', '-singlefile', str(out), str(png.with_suffix(''))], check=False)
        print(png)


if __name__ == '__main__':
    main()
