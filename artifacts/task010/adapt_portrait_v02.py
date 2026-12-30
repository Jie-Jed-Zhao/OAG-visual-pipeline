"""One position-only revision; no resampling, game access or overwrites."""
import json
from pathlib import Path
from PIL import Image, __version__ as pillow_version
from prepare_portrait import ROOT, digest, describe, save_new

def main():
    protected = {p.name: digest(p) for p in ROOT.iterdir() if p.is_file() and p.suffix in ('.png', '.json')}
    v01 = ROOT / 'task010_C02_neilina_import_v01.png'
    output = ROOT / 'task010_C02_neilina_import_v02.png'
    preview = ROOT / 'task010_C02_neilina_comparison_v02.png'
    report = ROOT / 'portrait-validation-v02.json'
    evidence = [
        ('屏幕截图 2026-12-07 200726.png', 'evidence-v01-appearance.png'),
        ('屏幕截图 2026-12-07 200744.png', 'evidence-v01-detail.png'),
        ('屏幕截图 2026-12-07 200817.png', 'evidence-v01-overview.png'),
    ]
    for p in [output, preview, report] + [ROOT / b for a, b in evidence]:
        if p.exists():
            raise FileExistsError(p)
    old = json.loads((ROOT / 'portrait-validation-v01.json').read_text(encoding='utf-8'))
    assert digest(v01) == old['output']['sha256']
    records = []
    for name, archive in evidence:
        src = Path('__LOCAL_EVIDENCE__') / name
        data = src.read_bytes()
        with (ROOT / archive).open('xb') as f:
            f.write(data)
        assert (ROOT / archive).read_bytes() == src.read_bytes()
        records.append(dict(source=str(src), archive=archive, sha256=digest(ROOT / archive)))
    with Image.open(v01) as im:
        im.load()
        assert im.mode == 'RGBA' and im.size == (1024, 1024)
        assert im.getchannel('A').crop((0, 0, 40, 1024)).getbbox() is None
        assert im.getchannel('A').crop((0, 0, 1024, 32)).getbbox() is None
        canvas = Image.new('RGBA', im.size, (0, 0, 0, 0))
        canvas.paste(im, (-40, -32))
        assert canvas.getchannel('A').histogram() == im.getchannel('A').histogram()
        assert canvas.crop((0, 0, 984, 992)).tobytes() == im.crop((40, 32, 1024, 1024)).tobytes()
        save_new(canvas, output)
    panels = Image.new('RGB', (1536, 512))
    for i, (path, color) in enumerate(((v01, (30,48,64,255)), (output, (30,48,64,255)), (output, (240,240,240,255)))):
        with Image.open(path) as im:
            bg = Image.new('RGBA', im.size, color)
            bg.alpha_composite(im)
            panels.paste(bg.convert('RGB').resize((512,512), Image.Resampling.LANCZOS), (i*512,0))
    save_new(panels, preview)
    info = describe(output)
    with Image.open(output) as im:
        im.verify()
    assert info['alpha_bbox'] == (123,232,803,992)
    assert all(digest(ROOT / p) == h for p,h in protected.items())
    task009 = json.loads((ROOT / 'recovery-evidence.json').read_text(encoding='utf-8'))['task009_protected_sha256']
    assert all(digest(ROOT.parent.parent / p) == h for p,h in task009.items())
    result = dict(pillow_version=pillow_version, output=info, input_sha256=digest(v01),
                  translation=[-40,-32], retained_scaled_size=[760,760], equivalent_source_offset=[108,232],
                  resampled=False, nontransparent_pixels_lost=False, alpha_histogram_unchanged=True,
                  shifted_rgba_pixels_exact=True, protected_hashes=protected, protected_unchanged=True,
                  task009_unchanged=True, evidence=records, preview=preview.name,
                  script_sha256=digest(Path(__file__)), game_acceptance='v02 NOT TESTED',
                  limitations=['32px transparent bottom gap introduced by upward translation; check game frame bottom',
                               'No inferred game transform; single conservative candidate only'])
    with report.open('x', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps(info))

if __name__ == '__main__':
    main()
