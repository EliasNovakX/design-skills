"""Deterministic locked-logo compositor; requires Pillow. Never edits sources."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compose(background, logo, output, expected_hash, x, y, width=None):
    background, logo, output = map(Path, (background, logo, output))
    audit_path = output.with_suffix('.audit.json')
    if output.suffix.lower() != '.png':
        raise ValueError('Output must be lossless PNG')
    if output.exists() or audit_path.exists():
        raise ValueError('Existing output files are protected')
    if output.resolve() in (logo.resolve(), background.resolve()):
        raise ValueError('Cannot overwrite sources')
    if digest(logo) != expected_hash.lower():
        raise ValueError('Logo hash mismatch: STOP')
    with Image.open(background) as source:
        if source.mode not in ('RGB', 'RGBA') or source.info.get('icc_profile'):
            raise ValueError('Use unprofiled RGB/RGBA background or color-managed editor')
        canvas = source.convert('RGBA')
    with Image.open(logo) as source:
        if source.format not in ('PNG', 'JPEG', 'WEBP') or source.mode not in ('RGB', 'RGBA', 'L', 'LA', 'P'):
            raise ValueError('Unsupported logo: provide an exported RGB/RGBA PNG')
        if getattr(source, 'n_frames', 1) != 1 or source.getexif().get(274, 1) != 1:
            raise ValueError('Animated or EXIF-oriented logo unsupported')
        if source.info.get('icc_profile'):
            raise ValueError('Profiled logo requires a color-managed editor; no silent conversion')
        mark = source.convert('RGBA')
        original_size = list(mark.size)
    if width is not None:
        if width <= 0:
            raise ValueError('Width must be positive')
        height = max(1, round(mark.height * width / mark.width))
        mark = mark.resize((width, height), Image.Resampling.LANCZOS)
    if x < 0 or y < 0 or x + mark.width > canvas.width or y + mark.height > canvas.height:
        raise ValueError('Logo must fit entirely in canvas')
    box = (x, y, x + mark.width, y + mark.height)
    expected = Image.alpha_composite(canvas.crop(box), mark)
    canvas.alpha_composite(mark, (x, y))
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, format='PNG')
    with Image.open(output) as saved:
        actual = saved.convert('RGBA').crop(box)
        matched = all(b.getbbox() is None for b in ImageChops.difference(actual, expected).split())
    if not matched or digest(logo) != expected_hash.lower():
        output.unlink(missing_ok=True)
        raise ValueError('Post-save verification failed')
    audit = dict(logo_sha256=expected_hash.lower(), background_sha256=digest(background),
                 output_sha256=digest(output), original_size=original_size,
                 placed_size=list(mark.size), position=[x, y],
                 mode='native-size' if width is None else 'uniform-resize-user-authorization-required',
                 source_unchanged=True, pixel_composite_verified=True,
                 note='Verifies deterministic alpha composite, not identity or visual quality.')
    audit_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding='utf-8')
    return audit


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--background', required=True)
    p.add_argument('--logo', required=True)
    p.add_argument('--output', required=True)
    p.add_argument('--sha256', required=True, help='Previously recorded original Logo SHA-256')
    p.add_argument('--x', required=True, type=int)
    p.add_argument('--y', required=True, type=int)
    p.add_argument('--width', type=int, help='Only with explicit permission to resample; omit for native size')
    a = p.parse_args()
    print(json.dumps(compose(a.background, a.logo, a.output, a.sha256, a.x, a.y, a.width), indent=2))
