"""Verify every declared original-logo placement against the FINAL board. Pillow required.
Manifest: {"placements":[{"logo":"/path/logo.png","sha256":"...","x":10,"y":20}]}
Optional width requires allow_uniform_resize=true. Paths resolve relative to manifest.
This validates pixels, not whether all visible trademarks have been declared.
"""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def equal(a, b):
    return a.size == b.size and all(x.getbbox() is None for x in ImageChops.difference(a, b).split())

def verify(background, output, manifest):
    background, output, manifest = map(Path, (background, output, manifest))
    cfg = json.loads(manifest.read_text(encoding='utf-8'))
    placements = cfg.get('placements', [])
    if not placements:
        raise ValueError('No declared logo placements')
    with Image.open(background) as im:
        if im.mode not in ('RGB','RGBA') or im.info.get('icc_profile'):
            raise ValueError('Unsupported background color mode/profile')
        expected = im.convert('RGBA')
    boxes, records = [], []
    for item in placements:
        p = Path(item['logo'])
        if not p.is_absolute():
            p = manifest.parent / p
        h = digest(p)
        if h != item['sha256'].lower():
            raise ValueError('Source hash mismatch')
        with Image.open(p) as im:
            if im.mode not in ('RGB','RGBA','L','LA','P') or im.info.get('icc_profile'):
                raise ValueError('Unsupported logo mode/profile')
            if getattr(im, 'n_frames', 1) != 1 or im.getexif().get(274,1) != 1:
                raise ValueError('Unsupported animation/orientation')
            mark = im.convert('RGBA')
        width = item.get('width')
        if width is not None:
            if item.get('allow_uniform_resize') is not True:
                raise ValueError('Resize authorization missing')
            if type(width) is not int or width < 1:
                raise ValueError('Invalid width')
            mark = mark.resize((width,max(1,round(mark.height*width/mark.width))),Image.Resampling.LANCZOS)
        x,y = item['x'],item['y']
        if type(x) is not int or type(y) is not int:
            raise ValueError('Coordinates must be integers')
        box=(x,y,x+mark.width,y+mark.height)
        if x<0 or y<0 or box[2]>expected.width or box[3]>expected.height:
            raise ValueError('Logo outside canvas')
        if any(x<b[2] and box[2]>b[0] and y<b[3] and box[3]>b[1] for b in boxes):
            raise ValueError('Overlapping logo placement regions')
        boxes.append(box)
        expected.alpha_composite(mark,(x,y))
        records.append({'logo_sha256':h,'box':box,'mode':'native' if width is None else 'authorized-uniform-resize'})
    with Image.open(output) as im:
        if im.format != 'PNG':
            raise ValueError('Final output must be lossless PNG')
        actual=im.convert('RGBA')
    if not equal(expected,actual):
        raise ValueError('Final board differs from original-logo composite')
    return {'passed':True,'instances':len(records),'placements':records,
            'background_sha256':digest(background),'output_sha256':digest(output),
            'manifest_sha256':digest(manifest),
            'limit':'Declared pixel composition only; inspect blank background and placement completeness separately.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('background','output','manifest','report'):
        p.add_argument('--'+name,required=True)
    a=p.parse_args()
    report=Path(a.report)
    if report.exists() or report.resolve() in {Path(v).resolve() for v in (a.background,a.output,a.manifest)}:
        p.error('Report must be a new separate file')
    try:
        result=verify(a.background,a.output,a.manifest)
    except Exception as e:
        report.parent.mkdir(parents=True,exist_ok=True)
        report.write_text(json.dumps({'passed':False,'error':str(e)},indent=2))
        raise SystemExit(str(e))
    report.parent.mkdir(parents=True,exist_ok=True)
    report.write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
