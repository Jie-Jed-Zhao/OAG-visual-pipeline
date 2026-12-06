"""Generate an original, deterministic native-portrait calibration image."""
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, __version__ as pillow_version

OUT = Path(__file__).resolve().parents[1] / 'artifacts/task007'
PNG = OUT / 'custom_portrait_test.png'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    image = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=26)
    large = ImageFont.load_default(size=38)

    def label(x, y, text, fill=(255, 255, 255, 255), big=False):
        draw.text((x, y), text, font=large if big else font, fill=fill,
                  stroke_width=1, stroke_fill=(15, 20, 35, 255))

    # Direct RGBA drawing preserves exact alpha, rather than compositing patches.
    draw.rectangle((0, 0, 1023, 11), fill=(255, 80, 80, 255))
    draw.rectangle((0, 1012, 1023, 1023), fill=(80, 150, 255, 255))
    draw.rectangle((0, 12, 11, 1011), fill=(80, 240, 130, 255))
    draw.rectangle((1012, 12, 1023, 1011), fill=(255, 205, 60, 255))
    for pos in range(64, 1024, 64):
        draw.line((pos, 0, pos, 24), fill='white', width=3)
        draw.line((pos, 999, pos, 1023), fill='white', width=3)
        draw.line((0, pos, 24, pos), fill='white', width=3)
        draw.line((999, pos, 1023, pos), fill='white', width=3)
    draw.rectangle((64, 64, 959, 959), outline=(255, 255, 255, 128), width=3)
    label(397, 27, 'TOP / Y=0')
    label(351, 970, 'BOTTOM / Y=1023')
    label(30, 460, 'LEFT')
    label(883, 460, 'RIGHT')
    for x, y, text in [(30, 82, 'TL'), (925, 82, 'TR'), (30, 906, 'BL'), (925, 906, 'BR')]:
        label(x, y, text, big=True)

    # Original geometric adventurer: translucent cape, opaque body/head/hair.
    draw.polygon([(512, 300), (280, 845), (744, 845)], fill=(110, 85, 240, 128))
    draw.polygon([(407, 403), (617, 403), (691, 735), (333, 735)], fill=(35, 135, 160, 255))
    draw.polygon([(402, 436), (333, 479), (293, 662), (350, 681)], fill=(237, 171, 120, 255))
    draw.polygon([(622, 436), (691, 479), (731, 662), (674, 681)], fill=(237, 171, 120, 255))
    draw.rectangle((475, 350, 549, 432), fill=(237, 171, 120, 255))
    draw.ellipse((413, 166, 611, 377), fill=(250, 194, 142, 255))
    draw.polygon([(414, 256), (413, 181), (465, 137), (565, 153), (613, 215),
                  (594, 274), (560, 209), (506, 238), (470, 212)], fill=(50, 35, 45, 255))
    draw.ellipse((457, 265, 471, 281), fill=(25, 30, 40, 255))
    draw.ellipse((551, 265, 565, 281), fill=(25, 30, 40, 255))
    draw.arc((473, 292, 550, 338), 10, 170, fill=(100, 45, 40, 255), width=5)
    draw.rectangle((349, 692, 675, 720), fill=(90, 55, 40, 255))
    draw.rectangle((487, 687, 537, 725), fill=(250, 200, 70, 255))
    draw.polygon([(369, 735), (497, 735), (475, 884), (357, 884)], fill=(45, 55, 80, 255))
    draw.polygon([(527, 735), (655, 735), (667, 884), (549, 884)], fill=(45, 55, 80, 255))
    draw.rectangle((338, 869, 481, 917), fill=(70, 40, 35, 255))
    draw.rectangle((543, 869, 686, 917), fill=(70, 40, 35, 255))

    # Center cross and ring: exact center line is x=y=512.
    draw.ellipse((482, 482, 542, 542), outline=(255, 40, 210, 255), width=4)
    draw.line((462, 512, 562, 512), fill=(255, 40, 210, 255), width=3)
    draw.line((512, 462, 512, 562), fill=(255, 40, 210, 255), width=3)
    label(390, 568, 'CENTER 512,512')
    label(86, 95, 'ALPHA')
    for y, alpha in [(145, 0), (230, 128), (315, 255)]:
        draw.rectangle((90, y, 210, y + 52), fill=(255, 60, 190, alpha))
        draw.rectangle((87, y - 3, 213, y + 55), outline=(255, 255, 255, 255), width=2)
        label(220, y + 12, str(alpha))
    label(730, 113, '1024 x 1024')
    label(747, 150, 'RGBA TEST')
    image.save(PNG, format='PNG', compress_level=9, optimize=False)

    with Image.open(PNG) as check:
        check.load()
        assert check.format == 'PNG' and check.size == (1024, 1024) and check.mode == 'RGBA'
        histogram = check.getchannel('A').histogram()
        probes = {str(alpha): check.getpixel((150, y + 26)) for y, alpha in [(145, 0), (230, 128), (315, 255)]}
        assert all(probes[str(a)][3] == a for a in (0, 128, 255))
        assert all(histogram[a] > 0 for a in (0, 128, 255))
        report = {'file': PNG.name, 'format': check.format, 'size': list(check.size),
            'mode': check.mode, 'bands': list(check.getbands()), 'pillow_version': pillow_version,
            'alpha_counts': {str(i): n for i, n in enumerate(histogram) if n},
            'alpha_probe_rgba': probes, 'sha256': hashlib.sha256(PNG.read_bytes()).hexdigest(),
            'bytes': PNG.stat().st_size}
    (OUT / 'validation.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
