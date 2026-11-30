#!/usr/bin/env python3
"""
Procedural Uzbek/Turkic PBR Albedo Texture Generator (PIL/Pillow).
Generates compact 256x256 PNG byte buffers to embed directly inside glTF 2.0 (.glb) files.
"""

import io
import math
import random
from PIL import Image, ImageDraw


def _to_png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def _noise_layer(w, h, seed, amplitude=14):
    rng = random.Random(seed)
    return [[rng.randint(-amplitude, amplitude) for _ in range(w)] for _ in range(h)]


def _clamp(v):
    return max(0, min(255, int(v)))


def gen_lamellar_steel(size=256) -> bytes:
    """Brushed Turkic lamellar steel armor plates with rivets and subtle wear."""
    img = Image.new("RGB", (size, size), (72, 80, 94))
    px = img.load()
    rng = random.Random(101)
    rows, cols = 8, 8
    rh, cw = size // rows, size // cols
    for y in range(size):
        row = y // rh
        ly = y % rh
        for x in range(size):
            col = (x + (row % 2) * (cw // 2)) // cw
            lx = (x + (row % 2) * (cw // 2)) % cw
            # Brushed horizontal sheen + plate bevel
            grad = int(18 * math.sin((ly / rh) * math.pi))
            streak = rng.randint(-6, 6)
            seam = -38 if (ly < 2 or lx < 2) else (16 if ly == 2 else 0)
            r = _clamp(68 + grad + streak + seam)
            g = _clamp(76 + grad + streak + seam)
            b = _clamp(92 + grad + streak + seam)
            px[x, y] = (r, g, b)
    draw = ImageDraw.Draw(img)
    for r_i in range(rows):
        for c_i in range(cols):
            cx = (c_i * cw + (r_i % 2) * (cw // 2) + cw // 2) % size
            cy = r_i * rh + rh // 2
            # Brass rivet
            draw.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=(215, 178, 62))
    return _to_png_bytes(img)


def gen_uzbek_atlas(size=256, primary=(182, 28, 36), accent=(232, 186, 56)) -> bytes:
    """Traditional Uzbek ikat/atlas woven diamond motif for capes, banners, and tents."""
    img = Image.new("RGB", (size, size), primary)
    px = img.load()
    rng = random.Random(202)
    step = 32
    for y in range(size):
        for x in range(size):
            # Subtle woven linen grain
            weave = ((x % 2) ^ (y % 2)) * 8 - 4 + rng.randint(-4, 4)
            dx = abs((x % step) - step // 2)
            dy = abs((y % step) - step // 2)
            d = dx + dy
            if d in (step // 2 - 2, step // 2 - 1, step // 2):
                c = accent
            elif d < 5:
                c = (245, 226, 150)
            else:
                c = primary
            px[x, y] = (_clamp(c[0] + weave), _clamp(c[1] + weave), _clamp(c[2] + weave))
    return _to_png_bytes(img)


def gen_uzbek_felt(size=256) -> bytes:
    """Warm white Boysun yurt felt with red & gold ornamental border band."""
    img = Image.new("RGB", (size, size), (236, 226, 208))
    px = img.load()
    rng = random.Random(303)
    for y in range(size):
        for x in range(size):
            n = rng.randint(-10, 10)
            # Felt wool fibers
            fiber = int(5 * math.sin(x * 0.25 + y * 0.12))
            base = (234, 224, 206)
            # Ornamental crimson/gold band near middle of UV
            if 108 <= y <= 148:
                if y in (108, 109, 147, 148):
                    base = (218, 172, 48)
                else:
                    dx = abs((x % 32) - 16)
                    dy = abs((y - 128))
                    if abs(dx - dy) <= 2:
                        base = (228, 184, 58)
                    else:
                        base = (168, 34, 34)
            px[x, y] = (_clamp(base[0] + n + fiber), _clamp(base[1] + n + fiber), _clamp(base[2] + n + fiber))
    return _to_png_bytes(img)


def gen_carved_wood(size=256, tint=(102, 58, 30)) -> bytes:
    """Aged walnut timber grain with plank seams."""
    img = Image.new("RGB", (size, size), tint)
    px = img.load()
    rng = random.Random(404)
    plank_h = size // 6
    for y in range(size):
        seam = -32 if (y % plank_h) < 2 else 0
        for x in range(size):
            grain = int(14 * math.sin(y * 0.35 + math.sin(x * 0.06) * 3.0))
            n = rng.randint(-5, 5)
            px[x, y] = (
                _clamp(tint[0] + grain + n + seam),
                _clamp(tint[1] + grain * 0.7 + n + seam),
                _clamp(tint[2] + grain * 0.5 + n + seam),
            )
    return _to_png_bytes(img)


def gen_weathered_stone(size=256, tint=(118, 114, 106), moss=True) -> bytes:
    """Weathered steppe basalt/sandstone with chiseled blocks and moss flecks."""
    img = Image.new("RGB", (size, size), tint)
    px = img.load()
    rng = random.Random(505)
    bh, bw = 42, 64
    for y in range(size):
        row = y // bh
        ly = y % bh
        for x in range(size):
            lx = (x + (row % 2) * (bw // 2)) % bw
            mortar = -28 if (ly < 2 or lx < 2) else 0
            speck = rng.randint(-14, 14)
            wobble = int(8 * math.sin(x * 0.09) * math.cos(y * 0.09))
            r = tint[0] + speck + wobble + mortar
            g = tint[1] + speck + wobble + mortar
            b = tint[2] + speck + wobble + mortar
            if moss and (math.sin(x * 0.08 + y * 0.05) + math.cos(y * 0.11)) > 1.35:
                r -= 20
                g += 16
                b -= 18
            px[x, y] = (_clamp(r), _clamp(g), _clamp(b))
    return _to_png_bytes(img)


def gen_dragon_scales(size=256) -> bytes:
    """Dark obsidian overlapping dragon scales with glowing ember crevices."""
    img = Image.new("RGB", (size, size), (24, 20, 28))
    px = img.load()
    rng = random.Random(606)
    sc = 24
    for y in range(size):
        row = y // sc
        ly = (y % sc) / sc
        for x in range(size):
            ox = (x + (row % 2) * (sc // 2)) % sc
            lx = (ox / sc) - 0.5
            dist = math.sqrt(lx * lx * 2.2 + (ly - 0.35) ** 2)
            n = rng.randint(-5, 5)
            if dist > 0.62:
                # Glowing ember vein between scales
                px[x, y] = (_clamp(155 + n), _clamp(42 + n), _clamp(14 + n))
            else:
                shade = int(28 * (1.0 - dist))
                px[x, y] = (_clamp(26 + shade + n), _clamp(22 + shade + n), _clamp(34 + shade + n))
    return _to_png_bytes(img)


def gen_chapan_striped(size=256) -> bytes:
    """Traditional Uzbek Bekasam striped robe fabric."""
    img = Image.new("RGB", (size, size), (48, 96, 82))
    px = img.load()
    rng = random.Random(707)
    palette = [
        (46, 98, 84),
        (36, 76, 68),
        (196, 156, 48),
        (46, 98, 84),
        (148, 42, 42),
        (36, 76, 68),
    ]
    for y in range(size):
        for x in range(size):
            band = (x // 10) % len(palette)
            c = palette[band]
            n = rng.randint(-6, 6) + ((y % 2) * 4 - 2)
            px[x, y] = (_clamp(c[0] + n), _clamp(c[1] + n), _clamp(c[2] + n))
    return _to_png_bytes(img)


def gen_horse_coat(size=256, base=(104, 56, 30)) -> bytes:
    """Glossy bay/chestnut equine coat texture."""
    img = Image.new("RGB", (size, size), base)
    px = img.load()
    rng = random.Random(808)
    for y in range(size):
        for x in range(size):
            hair = int(8 * math.sin(y * 0.8 + x * 0.05)) + rng.randint(-6, 6)
            px[x, y] = (_clamp(base[0] + hair), _clamp(base[1] + hair * 0.7), _clamp(base[2] + hair * 0.5))
    return _to_png_bytes(img)


def gen_desert_sandstone(size=256) -> bytes:
    """Red-ochre layered Kyzylkum desert sandstone."""
    return gen_weathered_stone(size=size, tint=(168, 114, 72), moss=False)


def gen_foliage_canopy(size=256) -> bytes:
    """Rich steppe chinor/juniper leaf cluster texture."""
    img = Image.new("RGB", (size, size), (56, 108, 46))
    draw = ImageDraw.Draw(img)
    rng = random.Random(909)
    for _ in range(420):
        x = rng.randint(0, size)
        y = rng.randint(0, size)
        r = rng.randint(5, 14)
        col = rng.choice([(44, 92, 36), (62, 118, 48), (82, 134, 54), (36, 78, 32)])
        draw.ellipse((x - r, y - r, x + r, y + r), fill=col)
    return _to_png_bytes(img)


# Cached texture registry
_CACHE = {}


def get_texture(name: str) -> bytes:
    if name in _CACHE:
        return _CACHE[name]
    generators = {
        "lamellar_steel": gen_lamellar_steel,
        "uzbek_atlas": gen_uzbek_atlas,
        "uzbek_atlas_blue": lambda: gen_uzbek_atlas(primary=(32, 78, 134), accent=(232, 188, 56)),
        "uzbek_felt": gen_uzbek_felt,
        "carved_wood": gen_carved_wood,
        "weathered_stone": gen_weathered_stone,
        "dragon_scales": gen_dragon_scales,
        "chapan_striped": gen_chapan_striped,
        "horse_coat": gen_horse_coat,
        "camel_fur": lambda: gen_horse_coat(base=(186, 146, 92)),
        "desert_sandstone": gen_desert_sandstone,
        "foliage_canopy": gen_foliage_canopy,
    }
    data = generators[name]()
    _CACHE[name] = data
    return data


if __name__ == "__main__":
    for k in [
        "lamellar_steel", "uzbek_atlas", "uzbek_atlas_blue", "uzbek_felt",
        "carved_wood", "weathered_stone", "dragon_scales", "chapan_striped",
        "horse_coat", "camel_fur", "desert_sandstone", "foliage_canopy",
    ]:
        b = get_texture(k)
        print(f"  [TEX] {k:<20} {len(b) / 1024:5.1f} KB")
