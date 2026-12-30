"""Task 010 only; preserve source, adapt once, refuse existing outputs."""
import hashlib
import json
from pathlib import Path
from PIL import Image, __version__ as pillow_version

ROOT = Path(__file__).resolve().parent
SOURCE = Path('__ART_SOURCE__/portrait.png')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def describe(path):
    with Image.open(path) as im:
        im.load()
        alpha = im.getchannel('A')
        hist = alpha.histogram()
        return dict(file=path.name, sha256=digest(path), bytes=path.stat().st_size,
                    format=im.format, size=list(im.size), mode=im.mode,
                    alpha_bbox=alpha.getbbox(), alpha_minmax=alpha.getextrema(),
                    alpha_zero=hist[0], alpha_partial=sum(hist[1:255]), alpha_opaque=hist[255])

def save_new(im, path):
    with path.open('xb') as f:
        im.save(f, format='PNG')

def main():
    archive = ROOT / 'task010_C02_neilina_source_v01.png'
    output = ROOT / 'task010_C02_neilina_import_v01.png'
    preview = ROOT / 'task010_C02_neilina_preview_v01.png'
    report = ROOT / 'portrait-validation-v01.json'
    for p in (archive, output, preview, report):
        if p.exists():
            raise FileExistsError(p)
    original = SOURCE.read_bytes()
    with Image.open(SOURCE) as im:
        im.load()
        assert im.format == 'PNG' and im.mode == 'RGBA'
        assert im.size == (1254, 1254), im.size
    with archive.open('xb') as f:
        f.write(original)
    with Image.open(archive) as im:
        # Face center is visually near source x=600; output x approximately 512.
        # Bottom flush; 264px top margin. No redraw, crop, or alpha cleanup.
        fitted = im.convert('RGBa').resize((760, 760), Image.Resampling.LANCZOS).convert('RGBA')
        canvas = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
        canvas.paste(fitted, (148, 264))
        save_new(canvas, output)
        panels = Image.new('RGB', (2048, 1024))
        for x, color in ((0, (240, 240, 240, 255)), (1024, (30, 48, 64, 255))):
            bg = Image.new('RGBA', canvas.size, color)
            bg.alpha_composite(canvas)
            panels.paste(bg.convert('RGB'), (x, 0))
        save_new(panels, preview)
    src, final = describe(archive), describe(output)
    with Image.open(output) as im:
        im.verify()
    assert final['format'] == 'PNG' and final['size'] == [1024, 1024] and final['mode'] == 'RGBA'
    assert final['alpha_zero'] > 0 and final['alpha_partial'] > 0
    assert final['alpha_bbox'][1] >= 264
    assert original == archive.read_bytes() == SOURCE.read_bytes()
    protected = json.loads((ROOT / 'recovery-evidence.json').read_text(encoding='utf-8'))['task009_protected_sha256']
    assert all(digest(ROOT.parent.parent / p) == h for p, h in protected.items())
    result = dict(pillow_version=pillow_version, source_path=str(SOURCE), source=src, output=final,
                  scaled_size=[760, 760], offset=[148, 264], scale_xy=[760/1254]*2,
                  method='Task 009 premultiplied-alpha LANCZOS method; Task 010 face-centered placement',
                  preview=preview.name, preview_sha256=digest(preview), script_sha256=digest(Path(__file__)),
                  original_unchanged=True, task009_protected_hashes_unchanged=True,
                  game_acceptance='NOT TESTED', art_candidate='Human reports Human and Supervisor accepted source',
                  limitations=['Top margin cannot restore any missing source pixels',
                               'No inferred universal game safe area; face visibility needs three-interface review',
                               'No redraw, stretch, color adjustment or alpha cleanup'])
    with report.open('x', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps(result, ensure_ascii=True))

if __name__ == '__main__':
    main()
