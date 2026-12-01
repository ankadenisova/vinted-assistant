#!/usr/bin/env python3
"""Prepare listing photos with ordinary, recorded edits only: rotate, crop, mild brightness.

Usage: python3 process_photos.py <item_dir> --plan plan.json
Reads <item_dir>/original/*, writes <item_dir>/processed/*.jpg without EXIF/GPS,
and <item_dir>/processed/edits.json with what was done. Originals are never changed.
"""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

EXTS = {'.jpg', '.jpeg', '.png', '.heic', '.webp'}
MAX_BRIGHTNESS = 1.15


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('item_dir', type=Path)
    ap.add_argument('--plan', type=Path, help='JSON: {"file": {"rotate": 90, "crop": [l,t,r,b], "brightness": 1.05}}')
    args = ap.parse_args()
    plan = json.loads(args.plan.read_text()) if args.plan else {}
    src = args.item_dir / 'original'
    out = args.item_dir / 'processed'
    out.mkdir(exist_ok=True)
    log = []
    for path in sorted(p for p in src.iterdir() if p.suffix.lower() in EXTS):
        before = sha256(path)
        step = plan.get(path.name, {})
        img = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
        rotate = int(step.get('rotate', 0))  # degrees counter-clockwise
        if rotate:
            img = img.rotate(rotate, expand=True)
        crop = step.get('crop', [0, 0, 1, 1])
        w, h = img.size
        img = img.crop((round(crop[0] * w), round(crop[1] * h), round(crop[2] * w), round(crop[3] * h)))
        brightness = min(float(step.get('brightness', 1.0)), MAX_BRIGHTNESS)
        if brightness != 1.0:
            img = ImageEnhance.Brightness(img).enhance(brightness)
        target = out / (path.stem.lower() + '.jpg')
        img.save(target, quality=93, subsampling=0)  # new file carries no EXIF, so no GPS
        assert sha256(path) == before, 'original changed'
        log.append({'original': path.name, 'sha256_original': before, 'output': target.name,
                    'rotate_ccw': rotate, 'crop_fraction': crop, 'brightness': brightness,
                    'generative_editing': False})
    (out / 'edits.json').write_text(json.dumps(log, ensure_ascii=False, indent=2) + '\n')
    print(f'{len(log)} photos -> {out}')


if __name__ == '__main__':
    main()
