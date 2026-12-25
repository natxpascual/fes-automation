import os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BRAIN = r"C:\Users\jlpas\.gemini\antigravity\brain\b1cea51d-5660-4d50-a516-02de2f803139"
SCRATCH = os.path.join(BRAIN, "scratch")
DL_DIR = os.path.join(SCRATCH, "dl")
PROJECT = r"c:\Users\jlpas\OneDrive\Documents\04. Decant Project"
ING_DIR = os.path.join(PROJECT, "assets", "ingredients")
BOTTLES_DIR = os.path.join(PROJECT, "assets", "bottles")
os.makedirs(ING_DIR, exist_ok=True)


def adaptive_warm_flood_fill(rgb: np.ndarray, min_luma=158, max_sat=36, max_step=18.0, bg_tol=44.0) -> tuple[np.ndarray, np.ndarray]:
    """
    Adaptive border-seeded BFS flood-fill that removes warm alabaster, travertine stone,
    AND soft pale beige studio shadows right up to the sharp edge of fruit/wood/spices.
    Protects internal white flesh (coconut, apple, lemon pith) because BFS only starts on borders.
    """
    h, w, _ = rgb.shape
    f = rgb.astype(np.float32)
    cmin = f.min(axis=2)
    cmax = f.max(axis=2)
    sat = cmax - cmin
    luma = 0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2]

    # Reference neutral background from bright border pixels
    border = np.concatenate([f[0, :, :], f[-1, :, :], f[:, 0, :], f[:, -1, :]], axis=0)
    b_luma = 0.299 * border[:, 0] + 0.587 * border[:, 1] + 0.114 * border[:, 2]
    b_sat = border.max(axis=1) - border.min(axis=1)
    good = border[(b_luma > 180) & (b_sat < 36)]
    bg_ref = np.median(good, axis=0) if len(good) > 10 else np.array([240.0, 236.0, 229.0])
    dist_ref = np.linalg.norm(f - bg_ref[None, None, :], axis=2)

    # Pixel eligible to be background: reasonably bright, low saturation (neutral/warm stone),
    # and not wildly different from the studio backdrop tone
    # Note: slight warm stone shadows can drop luma to ~160 while keeping sat <= 36
    is_cand = (luma >= min_luma) & (sat <= max_sat) & (dist_ref <= bg_tol + 24)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()

    # Seed all border pixels that match background candidate
    for x in range(w):
        for y in (0, h - 1):
            if is_cand[y, x] and dist_ref[y, x] <= bg_tol + 22 and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_cand[y, x] and dist_ref[y, x] <= bg_tol + 22 and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        y, x = q.popleft()
        cur = f[y, x]
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_cand[ny, nx]:
                step = np.linalg.norm(f[ny, nx] - cur)
                if step <= max_step or dist_ref[ny, nx] <= bg_tol * 0.72:
                    visited[ny, nx] = True
                    q.append((ny, nx))

    alpha = np.where(visited, 0, 255).astype(np.float32)

    # Also dissolve soft translucent pale shadow halos immediately adjacent to transparency
    for _ in range(3):
        bg = alpha < 64
        adj = np.zeros_like(bg)
        adj[1:, :] |= bg[:-1, :]; adj[:-1, :] |= bg[1:, :]
        adj[:, 1:] |= bg[:, :-1]; adj[:, :-1] |= bg[:, 1:]
        # Only soften neutral/warm-beige pixels (never colorful fruit peel or white inner flesh far from edge)
        edge = adj & (~bg) & (sat <= max_sat) & (luma >= min_luma - 10)
        alpha[edge] = 0.0

    # Final 1px anti-alias feather on remaining neutral rim
    bg = alpha < 128
    adj = np.zeros_like(bg)
    adj[1:, :] |= bg[:-1, :]; adj[:-1, :] |= bg[1:, :]
    adj[:, 1:] |= bg[:, :-1]; adj[:, :-1] |= bg[:, 1:]
    rim = adj & (~bg)
    alpha[rim & (sat <= max_sat + 6) & (luma >= 185)] *= 0.45

    return alpha.astype(np.uint8), bg_ref


def defringe(rgb: np.ndarray, alpha: np.ndarray, bg_ref: np.ndarray) -> np.ndarray:
    out = rgb.astype(np.float32).copy()
    a = alpha.astype(np.float32) / 255.0
    semi = (a > 0.03) & (a < 0.90)
    for c in range(3):
        est = (out[:, :, c] - bg_ref[c] * (1.0 - a)) / np.maximum(a, 0.28)
        out[semi, c] = np.clip(est[semi], 0, 255)
    return out.astype(np.uint8)


def remove_small_specks(alpha: np.ndarray, min_area=200) -> np.ndarray:
    h, w = alpha.shape
    solid = alpha > 24
    labels = np.zeros((h, w), dtype=np.int32)
    keep = np.zeros((h, w), dtype=bool)
    cur = 0
    for sy in range(h):
        for sx in range(w):
            if solid[sy, sx] and labels[sy, sx] == 0:
                cur += 1
                q = deque([(sy, sx)])
                labels[sy, sx] = cur
                coords = [(sy, sx)]
                while q:
                    y, x = q.popleft()
                    for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                        if 0 <= ny < h and 0 <= nx < w and solid[ny, nx] and labels[ny, nx] == 0:
                            labels[ny, nx] = cur
                            q.append((ny, nx))
                            coords.append((ny, nx))
                if len(coords) >= min_area:
                    for cy, cx in coords:
                        keep[cy, cx] = True
    return np.where(keep, alpha, 0).astype(np.uint8)


def save_cutout(rgb: np.ndarray, alpha: np.ndarray, bg_ref: np.ndarray, out_name: str, pad=4, min_area=220):
    alpha = remove_small_specks(alpha, min_area=min_area)
    ys, xs = np.where(alpha > 16)
    if len(ys) == 0:
        raise RuntimeError(f"Empty ingredient cutout: {out_name}")
    y0, y1 = max(0, int(ys.min()) - pad), min(alpha.shape[0], int(ys.max()) + 1 + pad)
    x0, x1 = max(0, int(xs.min()) - pad), min(alpha.shape[1], int(xs.max()) + 1 + pad)
    crgb = defringe(rgb[y0:y1, x0:x1], alpha[y0:y1, x0:x1], bg_ref)
    out = os.path.join(ING_DIR, out_name)
    Image.fromarray(np.dstack([crgb, alpha[y0:y1, x0:x1]]), mode="RGBA").save(out)
    print(f"  Saved {out_name}: {x1-x0}x{y1-y0}")


def cut_src(src_file: str, box, out_name: str, poly_keep=None, min_luma=160, max_sat=34, max_step=18.0, bg_tol=46.0, min_area=220, extra_mask_fn=None):
    im = Image.open(os.path.join(BRAIN, src_file)).convert("RGB").crop(box)
    rgb = np.array(im)
    if poly_keep is not None:
        # Paint outside polygon as flat border background color FIRST so BFS stops cleanly on fruit edge!
        pm = Image.new("L", im.size, 0)
        ImageDraw.Draw(pm).polygon(poly_keep, fill=255)
        pm_arr = np.array(pm)
        # Compute clean bg color from corners
        bg_col = np.median(rgb[:6, :6].reshape(-1, 3), axis=0).astype(np.uint8)
        rgb_masked = rgb.copy()
        rgb_masked[pm_arr < 128] = bg_col
    else:
        rgb_masked = rgb

    alpha, bg_ref = adaptive_warm_flood_fill(rgb_masked, min_luma=min_luma, max_sat=max_sat, max_step=max_step, bg_tol=bg_tol)
    if poly_keep is not None:
        pm = Image.new("L", im.size, 0)
        ImageDraw.Draw(pm).polygon(poly_keep, fill=255)
        alpha = np.minimum(alpha, np.array(pm))
    if extra_mask_fn is not None:
        alpha = extra_mask_fn(rgb, alpha)
    save_cutout(rgb, alpha, bg_ref, out_name, min_area=min_area)


def make_mandarin_left():
    im = Image.open(os.path.join(DL_DIR, "mandarin.png")).convert("RGBA")
    arr = np.array(im)
    ys, xs = np.where(arr[:, :, 3] > 20)
    pad = 4
    y0, y1 = max(0, int(ys.min()) - pad), min(arr.shape[0], int(ys.max()) + 1 + pad)
    x0, x1 = max(0, int(xs.min()) - pad), min(arr.shape[1], int(xs.max()) + 1 + pad)
    out = Image.fromarray(arr[y0:y1, x0:x1], mode="RGBA")
    out.thumbnail((340, 340), Image.Resampling.LANCZOS)
    out.save(os.path.join(ING_DIR, "versace-eros-flame-left.png"))
    print(f"  Saved versace-eros-flame-left.png: {out.size[0]}x{out.size[1]}")


def make_flame_pepper_vanilla_right():
    """
    Real black peppercorns scattered organically (individual peppercorns separated cleanly,
    NOT a flat oval sticker!) paired with clean vanilla pods from Rayhaan Lion card (ZERO pear!).
    """
    # 1. Clean vanilla pods strictly from x=272..470, y=545..790 (completely past the green pear!)
    rl = Image.open(os.path.join(BRAIN, "far_east_scents_rayhaan_lion_1797918754395.jpg")).convert("RGB").crop((272, 548, 468, 790))
    rl_arr = np.array(rl)
    rl_a, rl_bg = adaptive_warm_flood_fill(rl_arr, min_luma=160, max_sat=30, bg_tol=46)
    f = rl_arr.astype(np.float32)
    sat = f.max(axis=2) - f.min(axis=2)
    # Remove any purple lavender petal & green stem (vanilla pods are rich dark brown/espresso!)
    is_lavender = (f[:, :, 2] > f[:, :, 0] + 6) & (sat > 12)
    is_green = (f[:, :, 1] > f[:, :, 0] + 2)
    rl_a[is_lavender | is_green] = 0
    rl_a = remove_small_specks(rl_a, min_area=260)
    crgb = defringe(rl_arr, rl_a, rl_bg)
    ys, xs = np.where(rl_a > 20)
    van = Image.fromarray(np.dstack([crgb, rl_a]), mode="RGBA").crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    van = van.resize((205, int(205 * van.height / van.width)), Image.Resampling.LANCZOS)

    # 2. Pick individual crisp peppercorns from Wikimedia pepper.JPG edge/scattered zone (organic, separate round berries!)
    pep = Image.open(os.path.join(DL_DIR, "pepper.JPG")).convert("RGB")
    pa = np.array(pep)
    # Grab a loose scattered corner of real peppercorns (not packed diamond center!)
    sub = pa[15:230, 520:760]
    sf = sub.astype(np.float32)
    sluma = 0.299 * sf[:, :, 0] + 0.587 * sf[:, :, 1] + 0.114 * sf[:, :, 2]
    ssat = sf.max(axis=2) - sf.min(axis=2)
    # Keep dark round peppercorns cleanly on transparent bg
    p_alpha = np.where((sluma < 155) | (ssat > 30), 255, 0).astype(np.uint8)
    # Softly remove white fringe around peppercorns
    p_alpha = remove_small_specks(p_alpha, min_area=80)
    # Keep only top organic triangle/scatter so it sits loosely on the stone ledge
    pm = Image.new("L", (sub.shape[1], sub.shape[0]), 0)
    ImageDraw.Draw(pm).polygon([(45, 0), (195, 0), (235, 195), (5, 195)], fill=255)
    # Flip vertically so wide organic base sits on the table, scattered points taper upward!
    p_rgba = Image.fromarray(np.dstack([sub, np.minimum(p_alpha, np.array(pm))]), mode="RGBA")
    p_rgba = p_rgba.crop((0, 0, sub.shape[1], 145))  # upper scattered loose edge!
    pys, pxs = np.where(np.array(p_rgba)[:, :, 3] > 20)
    p_rgba = p_rgba.crop((int(pxs.min()), int(pys.min()), int(pxs.max()) + 1, int(pys.max()) + 1))
    # Rotate slightly so it feels casually spilled on the travertine ledge
    p_rgba = p_rgba.resize((175, int(175 * p_rgba.height / p_rgba.width)), Image.Resampling.LANCZOS)

    comp = Image.new("RGBA", (300, 270), (0, 0, 0, 0))
    comp.alpha_composite(van, (72, 16))
    comp.alpha_composite(p_rgba, (12, 138))
    ys, xs = np.where(np.array(comp)[:, :, 3] > 16)
    comp = comp.crop((max(0, int(xs.min()) - 4), max(0, int(ys.min()) - 4), min(300, int(xs.max()) + 5), min(270, int(ys.max()) + 5)))
    comp.save(os.path.join(ING_DIR, "versace-eros-flame-right.png"))
    print(f"  Saved versace-eros-flame-right.png: {comp.size[0]}x{comp.size[1]}")


def make_clean_travertine_texture():
    """
    Pure, uninterrupted warm travertine stone surface sampled strictly from the clean empty
    bottom band of mockups/far-east-scents-9x16-hawas.jpg (y=1140..1176) — ZERO bottle, ZERO fruit, ZERO text!
    """
    ref = Image.open(os.path.join(PROJECT, "mockups", "far-east-scents-9x16-hawas.jpg")).convert("RGB")
    rw, rh = ref.size
    clean_band = ref.crop((0, 1140, rw, 1178))  # verified pure travertine rows (min=181..195, mean=217..219)
    bw, bh = clean_band.size

    # Construct tall seamless stone slab by gently flipping + slight horizontal shift offsets
    # so there are zero repeating stripes!
    rows = 12
    plane = Image.new("RGB", (bw, bh * rows))
    for i in range(rows):
        b = clean_band if i % 2 == 0 else clean_band.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        if (i // 2) % 2 == 1:
            b = b.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        # Subtle horizontal roll so veining feels totally organic & non-repeating
        shift = (i * 137) % bw
        arr = np.roll(np.array(b), shift, axis=1)
        plane.paste(Image.fromarray(arr), (0, i * bh))

    # Resize smoothly to 1080 x 440 and apply delicate horizontal travertine softness
    plane = plane.resize((1080, 440), Image.Resampling.LANCZOS)
    plane = plane.filter(ImageFilter.GaussianBlur(0.8))
    p = np.array(plane).astype(np.float32)

    # Subtle vertical light gradient (slightly brighter sunlit surface in back, warmer near front edge)
    grad_y = np.linspace(1.06, 0.96, 440)[:, None, None]
    p = np.clip(p * grad_y, 0, 255)
    # Harmonize gently with warm alabaster/travertine #EAE0D1
    tint = np.array([239.0, 232.0, 221.0])
    p = np.clip(p * 0.78 + tint * 0.22, 0, 255).astype(np.uint8)

    out = os.path.join(PROJECT, "assets", "travertine-surface.jpg")
    Image.fromarray(p).save(out, quality=92)
    print(f"  Saved clean travertine-surface.jpg: 1080x440 (min={p.min()}, mean={p.mean():.1f})")


def main():
    print("Building pure travertine stone surface...")
    make_clean_travertine_texture()

    print("Extracting clean transparent ingredient cutouts (no beige boxes!)...")
    # 1. Khadlaj Island: Coconut half (left) + Pineapple & sandalwood curl (right)
    cut_src(
        "khadlaj_island_product_card_1797918756106.jpg",
        (78, 518, 306, 725),
        "khadlaj-island-left.png",
        min_luma=162, max_sat=30, bg_tol=48,
    )
    cut_src(
        "khadlaj_island_product_card_1797918756106.jpg",
        (215, 515, 515, 790),
        "khadlaj-island-right.png",
        poly_keep=[(88, 0), (300, 0), (300, 275), (0, 275), (0, 175), (85, 132)],
        min_luma=162, max_sat=30, bg_tol=48,
    )

    # 2. Khadlaj Island Vanilla Dunes: Cinnamon & vanilla bundle (left) + Praline & amber (right)
    cut_src(
        "far_east_scents_vanilla_dunes_card_1797918757863.jpg",
        (95, 420, 405, 665),
        "khadlaj-island-vanilla-dunes-left.png",
        poly_keep=[(0, 0), (260, 0), (260, 145), (175, 165), (145, 245), (0, 245)],
        min_luma=160, max_sat=32, bg_tol=52,
    )
    cut_src(
        "far_east_scents_vanilla_dunes_card_1797918757863.jpg",
        (262, 505, 435, 675),
        "khadlaj-island-vanilla-dunes-right.png",
        poly_keep=[(75, 0), (173, 0), (173, 170), (0, 170), (0, 88), (72, 74)],
        min_luma=160, max_sat=32, bg_tol=52,
    )

    # 3. Rayhaan Lion: Whole green pear (left) + lavender & vanilla (right, ZERO pear tip!)
    cut_src(
        "far_east_scents_rayhaan_lion_1797918754395.jpg",
        (115, 435, 280, 695),
        "rayhaan-lion-left.png",
        min_luma=160, max_sat=32, bg_tol=48,
    )
    cut_src(
        "far_east_scents_rayhaan_lion_1797918754395.jpg",
        (195, 445, 470, 795),
        "rayhaan-lion-right.png",
        poly_keep=[(90, 0), (275, 0), (275, 350), (0, 350), (0, 228), (88, 228)],
        min_luma=160, max_sat=30, bg_tol=48,
    )

    # 4. Hawas Ice: Frozen apple + bottom star anise (left) + Lemon slice + top star anise (right)
    cut_src(
        "rasasi_hawas_ice_card_1797918756517.jpg",
        (85, 455, 345, 760),
        "hawas-ice-left.png",
        poly_keep=[(0, 0), (255, 0), (255, 75), (208, 108), (212, 178), (255, 200), (255, 305), (0, 305)],
        min_luma=162, max_sat=30, bg_tol=48,
    )
    cut_src(
        "rasasi_hawas_ice_card_1797918756517.jpg",
        (278, 465, 488, 730),
        "hawas-ice-right.png",
        poly_keep=[(42, 0), (210, 0), (210, 265), (0, 265), (0, 100), (42, 70)],
        min_luma=162, max_sat=30, bg_tol=48,
    )

    # 5. Hawas Chrome: Whole ripe peach + vanilla pods (left, no yellow mango!) + Golden mango (right)
    cut_src(
        "far_east_scents_hawas_chrome_1797918756997.jpg",
        (65, 468, 435, 795),
        "hawas-chrome-left.png",
        poly_keep=[(0, 0), (255, 0), (255, 110), (190, 168), (190, 200), (370, 232), (370, 327), (0, 327)],
        min_luma=152, max_sat=34, max_step=24.0, bg_tol=66,
        extra_mask_fn=lambda rgb, a: np.where(
            # drop tiny bright yellow mango sliver peeking at right edge of peach
            (rgb[:, :, 0].astype(int) - rgb[:, :, 2].astype(int) > 105) & (rgb[:, :, 1].astype(int) > 155),
            0, a
        ).astype(np.uint8),
    )
    cut_src(
        "far_east_scents_hawas_chrome_1797918756997.jpg",
        (248, 535, 495, 735),
        "hawas-chrome-right.png",
        poly_keep=[(75, 0), (247, 0), (247, 200), (0, 200), (0, 120), (50, 40)],
        min_luma=152, max_sat=34, max_step=24.0, bg_tol=64,
    )

    # 6. Versace Eros: Fresh mint leaves + tonka beans (left) + Green apple wedge (right, ZERO tonka!)
    cut_src(
        "far_east_scents_versace_eros_final_1797918801304.jpg",
        (75, 450, 415, 745),
        "versace-eros-left.png",
        poly_keep=[(0, 0), (210, 0), (210, 140), (155, 170), (340, 175), (340, 295), (0, 295)],
        min_luma=160, max_sat=32, bg_tol=52,
    )
    cut_src(
        "far_east_scents_versace_eros_final_1797918801304.jpg",
        (242, 468, 465, 668),
        "versace-eros-right.png",
        poly_keep=[(0, 0), (223, 0), (223, 200), (0, 200)],
        min_luma=160, max_sat=32, bg_tol=52,
    )

    # 7. Versace Eros Flame: Mandarin orange (left) + Scattered black peppercorns & vanilla (right)
    make_mandarin_left()
    make_flame_pepper_vanilla_right()

    # 8. Afnan Supremacy Collector's Edition: Pineapple wedges (left) + Bergamot & oakmoss (right)
    cut_src(
        "far_east_scents_afnan_supremacy_collectors_edition_1797918757452.jpg",
        (80, 470, 325, 705),
        "afnan-supremacy-collectors-edition-left.png",
        poly_keep=[(0, 0), (165, 0), (220, 95), (155, 130), (165, 235), (0, 235)],
        min_luma=158, max_sat=32, bg_tol=50,
    )
    cut_src(
        "far_east_scents_afnan_supremacy_collectors_edition_1797918757452.jpg",
        (220, 455, 480, 745),
        "afnan-supremacy-collectors-edition-right.png",
        poly_keep=[(65, 0), (260, 0), (260, 290), (0, 290), (0, 145), (50, 120)],
        min_luma=158, max_sat=32, bg_tol=50,
    )


def make_check_sheet():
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
    trav = Image.open(os.path.join(PROJECT, "assets", "travertine-surface.jpg")).convert("RGBA")
    cols, rows = 4, 2
    cw, ch = 460, 420
    sheet = Image.new("RGBA", (cols * cw, rows * ch), (235, 231, 224, 255))
    d = ImageDraw.Draw(sheet)

    for i, slug in enumerate(slugs):
        r, c = divmod(i, cols)
        x0, y0 = c * cw, r * ch
        ledge = trav.resize((cw - 16, 135), Image.Resampling.LANCZOS)
        sheet.alpha_composite(ledge, (x0 + 8, y0 + ch - 143))
        d.rectangle([x0 + 8, y0 + 8, x0 + cw - 8, y0 + ch - 8], outline=(184, 151, 104, 110), width=1)

        b = Image.open(os.path.join(BOTTLES_DIR, f"{slug}.png")).convert("RGBA")
        bs = min(195 / b.width, 255 / b.height)
        bw, bh = int(b.width * bs), int(b.height * bs)
        b_r = b.resize((bw, bh), Image.Resampling.LANCZOS)
        bx = x0 + (cw - bw) // 2
        by = y0 + ch - 88 - bh

        li = Image.open(os.path.join(ING_DIR, f"{slug}-left.png")).convert("RGBA")
        ls = min(135 / li.width, 120 / li.height)
        li_r = li.resize((int(li.width * ls), int(li.height * ls)), Image.Resampling.LANCZOS)

        ri = Image.open(os.path.join(ING_DIR, f"{slug}-right.png")).convert("RGBA")
        rs = min(140 / ri.width, 125 / ri.height)
        ri_r = ri.resize((int(ri.width * rs), int(ri.height * rs)), Image.Resampling.LANCZOS)

        sheet.alpha_composite(li_r, (bx - int(li_r.width * 0.72), by + bh - li_r.height + 10))
        sheet.alpha_composite(b_r, (bx, by))
        sheet.alpha_composite(ri_r, (bx + bw - int(ri_r.width * 0.30), by + bh - ri_r.height + 14))

        d.text((x0 + 18, y0 + 16), slug, fill=(31, 29, 26, 255))

    out = os.path.join(SCRATCH, "ingredients_check.png")
    sheet.convert("RGB").save(out)
    print(f"Saved ingredients check sheet: {out}")


if __name__ == "__main__":
    main()
    make_check_sheet()
