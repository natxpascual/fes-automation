import os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

UPLOAD_DIR = r"C:\Users\jlpas\.gemini\antigravity\brain\b1cea51d-5660-4d50-a516-02de2f803139\.user_uploaded"
OUT_DIR = r"c:\Users\jlpas\OneDrive\Documents\04. Decant Project\assets\bottles"
SCRATCH_DIR = r"C:\Users\jlpas\.gemini\antigravity\brain\b1cea51d-5660-4d50-a516-02de2f803139\scratch"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SCRATCH_DIR, exist_ok=True)


def flood_fill_white(rgb: np.ndarray, min_val=242, max_spread=16, seeds=None, feather_iters=1) -> np.ndarray:
    """Return alpha mask (0..255 uint8) where background connected to seeds is transparent."""
    h, w, _ = rgb.shape
    cmin = rgb.min(axis=2)
    cmax = rgb.max(axis=2)
    is_bg_cand = (cmin >= min_val) & ((cmax - cmin) <= max_spread)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()

    if seeds is None:
        # All border pixels
        for x in range(w):
            if is_bg_cand[0, x] and not visited[0, x]:
                visited[0, x] = True
                q.append((0, x))
            if is_bg_cand[h - 1, x] and not visited[h - 1, x]:
                visited[h - 1, x] = True
                q.append((h - 1, x))
        for y in range(h):
            if is_bg_cand[y, 0] and not visited[y, 0]:
                visited[y, 0] = True
                q.append((y, 0))
            if is_bg_cand[y, w - 1] and not visited[y, w - 1]:
                visited[y, w - 1] = True
                q.append((y, w - 1))
    else:
        for sy, sx in seeds:
            if 0 <= sy < h and 0 <= sx < w and is_bg_cand[sy, sx] and not visited[sy, sx]:
                visited[sy, sx] = True
                q.append((sy, sx))

    while q:
        y, x = q.popleft()
        if y > 0 and not visited[y - 1, x] and is_bg_cand[y - 1, x]:
            visited[y - 1, x] = True
            q.append((y - 1, x))
        if y + 1 < h and not visited[y + 1, x] and is_bg_cand[y + 1, x]:
            visited[y + 1, x] = True
            q.append((y + 1, x))
        if x > 0 and not visited[y, x - 1] and is_bg_cand[y, x - 1]:
            visited[y, x - 1] = True
            q.append((y, x - 1))
        if x + 1 < w and not visited[y, x + 1] and is_bg_cand[y, x + 1]:
            visited[y, x + 1] = True
            q.append((y, x + 1))

    alpha = np.where(visited, 0, 255).astype(np.float32)

    # Soften 1px halo boundary pixels that are still very light/neutral
    if feather_iters > 0:
        for _ in range(feather_iters):
            # Find opaque pixels adjacent to transparent pixels
            bg = alpha < 128
            adj = np.zeros_like(bg)
            adj[1:, :] |= bg[:-1, :]
            adj[:-1, :] |= bg[1:, :]
            adj[:, 1:] |= bg[:, :-1]
            adj[:, :-1] |= bg[:, 1:]
            edge = adj & (~bg)
            # Distance from pure white (0 = white, 1 = dark)
            dist = (255.0 - cmin.astype(np.float32)) / 65.0
            dist = np.clip(dist, 0.0, 1.0)
            # Only feather neutral light fringe pixels
            neutral = (cmax - cmin) <= 22
            mask = edge & neutral & (cmin >= 205)
            alpha[mask] = np.minimum(alpha[mask], dist[mask] * 255.0)

    return alpha.astype(np.uint8)


def defringe_white(rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """Slightly darken semi-transparent edge pixels to remove white fringe halo."""
    out = rgb.astype(np.float32).copy()
    a = alpha.astype(np.float32) / 255.0
    semi = (a > 0.02) & (a < 0.92)
    # Un-premultiply against white background (255)
    for c in range(3):
        est = (out[:, :, c] - 255.0 * (1.0 - a)) / np.maximum(a, 0.15)
        out[semi, c] = np.clip(est[semi], 0, 255)
    return out.astype(np.uint8)


def crop_and_save(rgb: np.ndarray, alpha: np.ndarray, out_path: str, pad=10):
    ys, xs = np.where(alpha > 12)
    if len(ys) == 0:
        raise RuntimeError(f"Empty cutout for {out_path}")
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(alpha.shape[0], int(ys.max()) + 1 + pad)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(alpha.shape[1], int(xs.max()) + 1 + pad)
    clean_rgb = defringe_white(rgb[y0:y1, x0:x1], alpha[y0:y1, x0:x1])
    rgba = np.dstack([clean_rgb, alpha[y0:y1, x0:x1]])
    img = Image.fromarray(rgba, mode="RGBA")
    img.save(out_path)
    print(f"Saved {os.path.basename(out_path)}: {img.size[0]}x{img.size[1]}")


def process_white_bg(src_name: str, slug: str, crop_box=None, min_val=240, max_spread=16, extra_seeds=None, extra_min_val=228):
    path = os.path.join(UPLOAD_DIR, src_name)
    im = Image.open(path).convert("RGB")
    if crop_box is not None:
        im = im.crop(crop_box)
    rgb = np.array(im)
    alpha = flood_fill_white(rgb, min_val=min_val, max_spread=max_spread, feather_iters=2)
    if extra_seeds:
        inner = flood_fill_white(rgb, min_val=extra_min_val, max_spread=14, seeds=extra_seeds, feather_iters=1)
        alpha = np.minimum(alpha, inner)
    crop_and_save(rgb, alpha, os.path.join(OUT_DIR, f"{slug}.png"), pad=10)


def dump_rayhaan_rotated():
    path = os.path.join(UPLOAD_DIR, "media_1797919188173_fbc1740d.jpg")
    im = Image.open(path).convert("RGB")
    # Bottle left edge tilts so top is right of bottom (dx/dy = -0.32424 => -17.96 deg)
    # Rotating CCW by +17.96 deg stands it upright!
    rot = im.rotate(17.96, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(0, 0, 0))
    arr = np.array(rot)
    h, w, _ = arr.shape
    rot.save(os.path.join(SCRATCH_DIR, "rayhaan_rot_raw.png"))

    # Draw coordinate grid to inspect exact upright bottle & cap coordinates
    grid = rot.copy()
    d = ImageDraw.Draw(grid)
    for x in range(0, w, 100):
        d.line([(x, 0), (x, h)], fill=(0, 255, 0), width=1)
        d.text((x + 3, 5), str(x), fill=(0, 255, 0))
        d.text((x + 3, h - 20), str(x), fill=(0, 255, 0))
    for y in range(0, h, 100):
        d.line([(0, y), (w, y)], fill=(0, 255, 0), width=1)
        d.text((5, y + 3), str(y), fill=(0, 255, 0))
        d.text((w - 35, y + 3), str(y), fill=(0, 255, 0))
    grid.save(os.path.join(SCRATCH_DIR, "rayhaan_rot_grid.png"))
    print(f"Saved rayhaan_rot_grid.png: {w}x{h}")


def main():
    # 1. Khadlaj Island
    process_white_bg("media_1797919069129_f7ecd835.jpg", "khadlaj-island", min_val=238, max_spread=18)
    # 2. Khadlaj Island Vanilla Dunes
    process_white_bg("media_1797919128773_a301d445.jpg", "khadlaj-island-vanilla-dunes", min_val=238, max_spread=18)
    # 3. Hawas Ice (white coiled cap! strict threshold + crop reflection below y=949)
    process_white_bg("media_1797919206326_1e45bc73.jpg", "hawas-ice", crop_box=(0, 0, 1024, 949), min_val=248, max_spread=10)
    # 4. Hawas Chrome (crop out box on left: bottle is x=1148..1864)
    process_white_bg("media_1797919245005_3573bef2.jpg", "hawas-chrome", crop_box=(1120, 0, 1900, 2000), min_val=246, max_spread=10)
    # 5. Versace Eros (crop gray studio shadow below y=1058)
    process_white_bg("media_1797919327424_5cd30206.jpg", "versace-eros", crop_box=(0, 0, 1000, 1058), min_val=240, max_spread=16)
    # 6. Versace Eros Flame
    process_white_bg("media_1797919349443_d7e3ccba.jpg", "versace-eros-flame", min_val=240, max_spread=16)
    # 7. Afnan Supremacy Collector's Edition (matte white bottle + white hole inside top ring cap)
    process_white_bg(
        "media_1797919520812_bb22ab21.jpg",
        "afnan-supremacy-collectors-edition",
        min_val=248,
        max_spread=10,
        extra_seeds=[(250, 800)],
        extra_min_val=228,
    )
    # 8. Rayhaan Lion - dump rotated grid for exact upright mask
    dump_rayhaan_rotated()


if __name__ == "__main__":
    main()
