"""Recolors the official Telegram Desktop icons in Resources/art into EasyGram's bright orange (#FF7A00)."""
import os
from PIL import Image

# Default EasyGram gradient: Bright orange (#FF9A33 -> #F26500)
TOP = (0xFF, 0x9A, 0x33)
BOT = (0xF2, 0x65, 0x00)

def recolor(im):
    im = im.convert('RGBA')
    w, h = im.size
    px = im.load()
    for y in range(h):
        t = y / max(1, h - 1)
        tr = TOP[0] + (BOT[0] - TOP[0]) * t
        tg = TOP[1] + (BOT[1] - TOP[1]) * t
        tb = TOP[2] + (BOT[2] - TOP[2]) * t
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            # How "blue" vs "white" is this pixel? (plane is white, circle is blue)
            if b > r + 8:
                white_mix = min(1.0, r / max(1.0, b))
                # Blend from orange gradient (at pure blue) toward white (at anti-aliased plane edge)
                nr = int(round(tr * (1.0 - white_mix) + 255.0 * white_mix))
                ng = int(round(tg * (1.0 - white_mix) + 255.0 * white_mix))
                nb = int(round(tb * (1.0 - white_mix) + 255.0 * white_mix))
                px[x, y] = (nr, ng, nb, a)
    return im

def save(art):
    for name in os.listdir(art):
        if not name.endswith('.png'):
            continue
        if name.startswith(('icon', 'logo_')):
            path = os.path.join(art, name)
            with Image.open(path) as im:
                recolor(im).save(path)

    ico_path = os.path.join(art, 'icon256.ico')
    base_png = os.path.join(art, 'icon256.png')
    if os.path.exists(base_png):
        sizes = (256, 48, 32, 24, 16)
        with Image.open(base_png) as src:
            images = [src.resize((s, s), Image.Resampling.LANCZOS) for s in sizes]
        images[0].save(
            ico_path,
            sizes=[(s, s) for s in sizes],
            append_images=images[1:],
        )
