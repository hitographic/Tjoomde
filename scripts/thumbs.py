"""Run after updating product photos. Requires Pillow."""
from pathlib import Path
from PIL import Image, ImageOps

assets = Path(__file__).resolve().parents[1] / 'assets'
(assets / 'thumbs').mkdir(exist_ok=True)
for path in (assets / 'variant-images').glob('*.jp*g'):
    with Image.open(path) as image:
        thumb = ImageOps.fit(ImageOps.exif_transpose(image), (480,480), Image.Resampling.LANCZOS)
        thumb.convert('RGB').save(assets / 'thumbs' / (path.stem+'.jpg'), quality=88)
