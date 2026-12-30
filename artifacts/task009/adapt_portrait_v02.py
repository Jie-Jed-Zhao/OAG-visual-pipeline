"""Task 009 display adaptation candidate; no generation or game access."""
import hashlib
import json
from pathlib import Path
from PIL import Image, __version__ as pillow_version
from prepare_portrait import describe, save_new

ROOT = Path(__file__).resolve().parent

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    source = ROOT / 'task009_C08_aola_source_v01.png'
    v01 = ROOT / 'task009_C08_aola_import_v01.png'
    old_report = ROOT / 'portrait-validation-v01.json'
    protected = [source, v01, old_report, ROOT / 'task009_C08_aola_preview_v01.png']
    before = {p.name: digest(p) for p in protected}
    old = json.loads(old_report.read_text(encoding='utf-8'))
    assert before[source.name] == old['source']['sha256']
    assert before[v01.name] == old['output']['sha256']
    output = ROOT / 'task009_C08_aola_import_v02.png'
    preview = ROOT / 'task009_C08_aola_comparison_v02.png'
    report = ROOT / 'portrait-validation-v02.json'
    evidence = [
        (Path('__LOCAL_EVIDENCE__'), ROOT / 'evidence-v01-appearance.png'),
        (Path('__LOCAL_EVIDENCE__'), ROOT / 'evidence-v01-detail.png'),
        (Path('__LOCAL_EVIDENCE__'), ROOT / 'evidence-v01-overview.png'),
    ]
    for p in [output, preview, report] + [b for a, b in evidence]:
        if p.exists():
            raise FileExistsError(p)
    evidence_records = []
    for original, archive in evidence:
        data = original.read_bytes()
        with archive.open('xb') as stream:
            stream.write(data)
        assert digest(original) == digest(archive)
        evidence_records.append(dict(source=str(original), archive=archive.name, sha256=digest(archive)))
    with Image.open(source) as im:
        im.load()
        assert im.size == (1254, 1254) and im.mode == 'RGBA'
        fitted = im.convert('RGBa').resize((768, 768), Image.Resampling.LANCZOS).convert('RGBA')
        canvas = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
        canvas.paste(fitted, (80, 256))
        save_new(canvas, output)
    # Left: v01 dark; middle: v02 dark; right: v02 light. Not a game simulation.
    panels = Image.new('RGB', (1536, 512))
    for index, (path, color) in enumerate(((v01, (30,48,64,255)), (output, (30,48,64,255)), (output, (240,240,240,255)))):
        with Image.open(path) as im:
            bg = Image.new('RGBA', im.size, color)
            bg.alpha_composite(im)
            panels.paste(bg.convert('RGB').resize((512,512), Image.Resampling.LANCZOS), (index*512,0))
    save_new(panels, preview)
    info = describe(output)
    assert info['size'] == [1024,1024] and info['mode'] == 'RGBA'
    assert info['alpha_zero'] > 0 and info['alpha_partial'] > 0
    with Image.open(output) as im:
        im.verify()
    after = {p.name: digest(p) for p in protected}
    assert before == after
    result = dict(pillow_version=pillow_version, output=info, source_sha256=before[source.name],
                  scaled_size=[768,768], offset=[80,256], scale_vs_v01=0.8,
                  scale_xy=[768/1254,768/1254], resampling='premultiplied-alpha LANCZOS from archived source',
                  transform_v01_to_v02='x2=0.8*x1+54.4; y2=0.8*y1+204.8',
                  protected_hashes_before=before, protected_hashes_after=after,
                  evidence=evidence_records, preview=preview.name,
                  game_status='v01: Human PASS WITH MINOR REVISIONS; v02: NOT TESTED',
                  limitations=['No inferred game transform or safe area proven', 'No redraw, warp, RGB/alpha cleanup',
                               'Bottom flush preserves existing half-body cut; smaller thumbnail needs Human review'])
    with report.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps(info, ensure_ascii=True))

if __name__ == '__main__':
    main()
