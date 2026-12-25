import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SCRATCH = r"C:\Users\jlpas\.gemini\antigravity\brain\b1cea51d-5660-4d50-a516-02de2f803139\scratch"
OUT_DIR = r"c:\Users\jlpas\OneDrive\Documents\04. Decant Project\assets\bottles"

def cut_rayhaan_lion():
    raw = Image.open(os.path.join(SCRATCH, "rayhaan_rot_raw.png")).convert("RGB")
    arr = np.array(raw)
    h, w, _ = arr.shape

    # Supersampled 4x mask for crisp anti-aliased edges
    S = 4
    mask_hi = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(mask_hi)

    def P(x, y):
        return (x * S, y * S)

    # 1. Cap cylinder (left edge x=579, right edge x=779, subtle oval top peaking at y=182)
    cap_poly = [
        P(579, 206),
        P(582, 198),
        P(592, 191),
        P(615, 185),
        P(650, 182),
        P(695, 181),
        P(738, 184),
        P(764, 190),
        P(775, 197),
        P(779, 205),
        P(781, 354),  # slight flare into collar
        P(780, 392),
        P(579, 412),
        P(579, 206),
    ]
    d.polygon(cap_poly, fill=255)

    # 2. Main matte-black bottle body (front face + right embossed RAYHAAN bevel)
    # Corners gently rounded with small bevel arc
    body_poly = [
        P(396, 444),   # top-left bevel start
        P(401, 434),
        P(412, 427),
        P(580, 399),   # left of cap collar
        P(780, 369),   # right of cap collar
        P(845, 360),   # top front-right edge
        P(862, 360),
        P(880, 363),
        P(956, 381),   # top-right bevel
        P(966, 387),
        P(971, 398),   # right vertical top
        P(973, 910),   # right vertical bottom (clean cut just above rock overlap)
        P(967, 922),
        P(954, 932),
        P(886, 976),   # under bevel into bottom-right front corner
        P(856, 994),
        P(832, 998),
        P(540, 1022),  # bottom-front lowest point (measured 1022-1023 at x=520..550)
        P(496, 1020),
        P(416, 1004),  # bottom-left curve
        P(402, 997),
        P(396, 985),   # left vertical bottom
    ]
    d.polygon(body_poly, fill=255)

    mask = mask_hi.resize((w, h), Image.Resampling.LANCZOS)
    # Tighten edge slightly (0.4px blur for optical softness, no white fringe)
    alpha = np.array(mask)

    # Auto-crop with uniform 10px padding
    ys, xs = np.where(alpha > 12)
    pad = 10
    y0, y1 = max(0, int(ys.min()) - pad), min(h, int(ys.max()) + 1 + pad)
    x0, x1 = max(0, int(xs.min()) - pad), min(w, int(xs.max()) + 1 + pad)

    rgba = np.dstack([arr[y0:y1, x0:x1], alpha[y0:y1, x0:x1]])
    out_path = os.path.join(OUT_DIR, "rayhaan-lion.png")
    Image.fromarray(rgba, mode="RGBA").save(out_path)
    print(f"Saved rayhaan-lion.png: {x1-x0}x{y1-y0}")


def make_contact_sheet():
    slugs = [
        "khadlaj-island",
        "khadlaj-island-vanilla-dunes",
        "rayhaan-lion",
        "hawas-ice",
        "hawas-chrome",
        "versace-eros",
        "versace-eros-flame",
        "afnan-supremacy-collectors-edition",
    ]
    cols, rows = 4, 2
    cw, ch = 400, 480
    sheet = Image.new("RGBA", (cols * cw, rows * ch), (247, 244, 239, 255))  # #F7F4EF warm alabaster
    draw = ImageDraw.Draw(sheet)

    for i, slug in enumerate(slugs):
        r, c = divmod(i, cols)
        x0, y0 = c * cw, r * ch
        draw.rectangle([x0 + 8, y0 + 8, x0 + cw - 8, y0 + ch - 8], outline=(184, 151, 104, 90), width=1)

        im = Image.open(os.path.join(OUT_DIR, f"{slug}.png")).convert("RGBA")
        # Scale to fit cell
        max_w, max_h = cw - 60, ch - 95
        scale = min(max_w / im.width, max_h / im.height)
        nw, nh = int(im.width * scale), int(im.height * scale)
        im_r = im.resize((nw, nh), Image.Resampling.LANCZOS)

        px = x0 + (cw - nw) // 2
        py = y0 + 28 + (max_h - nh) // 2

        # Soft ground shadow
        sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sw = int(nw * 0.72)
        sy = py + nh - 6
        sd.ellipse([x0 + (cw - sw)//2 - x0, sy - y0 - 8, x0 + (cw + sw)//2 - x0, sy - y0 + 10], fill=(31, 29, 26, 48))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        sheet.alpha_composite(sh, (x0, y0))

        sheet.alpha_composite(im_r, (px, py))
        draw.text((x0 + 20, y0 + ch - 38), f"{slug} ({im.width}x{im.height})", fill=(31, 29, 26, 255))

    out = os.path.join(SCRATCH, "bottles_check.png")
    sheet.convert("RGB").save(out)
    print(f"Saved contact sheet: {out}")


if __name__ == "__main__":
    cut_rayhaan_lion()
    make_contact_sheet()
