"""Task 009 only: archive supplied PNG, fit without stretch, verify and preview."""
import hashlib
import json
from pathlib import Path
from PIL import Image, __version__ as pillow_version

ROOT = Path(__file__).resolve().parent
SOURCE = Path('__ART_SOURCE__/portrait.png')

def save_new(image, path):
    with path.open('xb') as stream:
        image.save(stream, format='PNG')

def describe(path):
    with Image.open(path) as image:
        image.load()
        alpha = image.getchannel('A')
        hist = alpha.histogram()
        return dict(file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    bytes=path.stat().st_size, format=image.format, size=list(image.size),
                    mode=image.mode, alpha_bbox=alpha.getbbox(), alpha_minmax=alpha.getextrema(),
                    alpha_zero=hist[0], alpha_partial=sum(hist[1:255]), alpha_opaque=hist[255])

def main():
    archive = ROOT / 'task009_C08_aola_source_v01.png'
    final = ROOT / 'task009_C08_aola_import_v01.png'
    preview = ROOT / 'task009_C08_aola_preview_v01.png'
    report = ROOT / 'portrait-validation-v01.json'
    for path in (archive, final, preview, report):
        if path.exists():
            raise FileExistsError(path)
    original = SOURCE.read_bytes()
    with archive.open('xb') as stream:
        stream.write(original)
    with Image.open(archive) as image:
        image.load()
        assert image.format == 'PNG' and image.mode == 'RGBA' and image.size == (1254, 1254)
        # Premultiplied alpha avoids transparent RGB contaminating resize edges.
        fitted = image.convert('RGBa').resize((960, 960), Image.Resampling.LANCZOS).convert('RGBA')
        canvas = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
        canvas.paste(fitted, (32, 64))  # no mask: retain alpha without squaring it
        save_new(canvas, final)
        panels = Image.new('RGB', (2048, 1024))
        for x, color in ((0, (240, 240, 240, 255)), (1024, (30, 48, 64, 255))):
            bg = Image.new('RGBA', canvas.size, color)
            bg.alpha_composite(canvas)
            panels.paste(bg.convert('RGB'), (x, 0))
        save_new(panels, preview)
    source_info, final_info = describe(archive), describe(final)
    assert original == archive.read_bytes() == SOURCE.read_bytes()
    assert final_info['size'] == [1024, 1024] and final_info['mode'] == 'RGBA'
    assert final_info['alpha_zero'] > 0 and final_info['alpha_partial'] > 0
    result = dict(pillow_version=pillow_version, source_path=str(SOURCE),
                  source=source_info, output=final_info,
                  operations=['byte-exact archive', 'premultiplied-alpha LANCZOS 1254 to 960 square',
                              'place at (32,64) on transparent 1024 square; bottom flush'],
                  no_repaint=True, no_color_or_alpha_cleanup=True,
                  original_unchanged=True, preview=preview.name,
                  game_acceptance='NOT TESTED', visual_review='See README; technical checks do not certify art or edges')
    with report.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps(result, ensure_ascii=True))

if __name__ == '__main__':
    main()
