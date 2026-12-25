import base64
import os
import subprocess
import numpy as np
from PIL import Image, ImageFilter

PROJECT_DIR = r"c:\Users\jlpas\OneDrive\Documents\04. Decant Project"
HERO_SRC = os.path.join(PROJECT_DIR, "assets", "studio", "versace-eros-sand-hero.jpg")
WORDMARK_PATH = os.path.join(PROJECT_DIR, "assets", "logo-wordmark.svg")
OUT_PNG = os.path.join(PROJECT_DIR, "cards", "9x16", "versace-eros.png")
SCRATCH = r"C:\Users\jlpas\.gemini\antigravity\brain\b1cea51d-5660-4d50-a516-02de2f803139\scratch"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

os.makedirs(SCRATCH, exist_ok=True)
os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)


def build_seamless_1080x1920_backdrop() -> str:
    """
    Build a 1080x1920 seamless full-bleed studio backdrop from the real Nano Banana photo:
    - Gently scales the uncropped 756x1344 photo (mint + bottle + vanilla + apple all intact!)
      so the hero subject sits cleanly in y=455..1195.
    - Seamlessly mirrors/blends the real plaster wall above (y=0..455) and real rippled
      champagne sand below (y=1195..1920) with soft cosine feather transitions.
    """
    src = Image.open(HERO_SRC).convert("RGB")
    sw, sh = src.size  # 756x1344

    # Crop strictly the crisp subject band (top wall down to right under lowest vanilla pod/apple)
    # In 756x1344: cap top ~352, bottle bottom ~1003, vanilla bottom ~1115 -> take y=275..1160 (885px tall)
    # Resize to width=1080 -> height = 885 * 1080/756 = 1264px? Too tall!
    # Wait: if we resize FULL width to 1080, mint-to-apple spans ~98% of width.
    # Let's check: keep hero width=1080? Then cap-to-vanilla is (1115-352)*1080/756 = 1090px tall!
    # We have y=485..1235 = 750px vertical window between header and notes!
    # Solution: gently shrink the hero subject to ~75% scale (width=810px -> height=1440px, subject 817px tall?
    # Wait: 750/1090 = 0.69 -> width=745px) and seamlessly extend the side plaster wall + sand ripples
    # to full 1080px width using soft feathered side extension from the exact photo edge tones!
    # Even better: use 0.72 scale -> bottle+mint+apple = ~785px tall, fits y=450..1235 with ZERO cropping!
    scale = 0.70
    full_w, full_h = int(round(sw * (1080.0 / sw) * scale)), int(round(sh * (1080.0 / sw) * scale))
    # full_w = 756, full_h = 1344 (same resolution as original — zero upscaling blur!)
    hero = src.resize((full_w, full_h), Image.Resampling.LANCZOS)
    h_arr = np.array(hero).astype(np.float32)

    canvas = np.zeros((1920, 1080, 3), dtype=np.float32)

    # Place hero horizontally centered (x = 162..918)
    hx = (1080 - full_w) // 2
    # Vertical placement: cap top in hero is y=352 -> we want cap top at y=490 -> hy = 490 - 352 = 138!
    # Then bottle bottom is at 138 + 1003 = 1141, lowest vanilla pod is at 138 + 1110 = 1248!
    # And bottom of hero is at 138 + 1344 = 1482!
    hy = 132  # cap top ~484, bottle bottom ~1135, vanilla tip ~1242, hero bottom ~1476

    # 1. Clean full-width edge extension: smoothly blend ONLY clean edge background tones
    # (ZERO mirrored bottle, ZERO mirrored mint, ZERO mirrored apple!)
    # Use a soft horizontal vignette fade into the warm sunlit plaster (top) & champagne sand (bottom)
    # sampled strictly from the clean outer wall/sand pixels of the photo.
    row_bg_l = np.zeros((full_h, 3), dtype=np.float32)
    row_bg_r = np.zeros((full_h, 3), dtype=np.float32)
    for y in range(full_h):
        if y < 740 or y > 1060:
            # pure plaster wall or pure sand rows — take exact outer column colors
            row_bg_l[y] = np.median(h_arr[y, :14, :], axis=0)
            row_bg_r[y] = np.median(h_arr[y, -14:, :], axis=0)
        else:
            # rows overlapping mint/apple — linearly interpolate cleanly from pure wall (y=730) to pure sand (y=1070)
            t = (y - 740) / (1060 - 740)
            row_bg_l[y] = (1.0 - t) * np.median(h_arr[715:735, :18, :], axis=(0, 1)) + t * np.median(h_arr[1065:1085, :18, :], axis=(0, 1))
            row_bg_r[y] = (1.0 - t) * np.median(h_arr[715:735, -18:, :], axis=(0, 1)) + t * np.median(h_arr[1065:1085, -18:, :], axis=(0, 1))
    # Smooth row colors vertically so there are zero horizontal streaks
    row_bg_l = np.array(Image.fromarray(np.clip(row_bg_l[:, None, :], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18)))[:, 0, :].astype(np.float32)
    row_bg_r = np.array(Image.fromarray(np.clip(row_bg_r[:, None, :], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18)))[:, 0, :].astype(np.float32)

    ext = np.zeros((full_h, 1080, 3), dtype=np.float32)
    ext[:, :hx, :] = row_bg_l[:, None, :]
    ext[:, hx + full_w:, :] = row_bg_r[:, None, :]
    ext[:, hx:hx + full_w, :] = h_arr

    # Feather the left & right edges of the photo gently over 72px into the pure wall/sand wings
    # (note: mint starts around x~2 inside hero? Keep feather narrower on mint side so mint stays 100% crisp!)
    fade_l, fade_r = 18, 42
    # Wait: EVEN cleaner — place the photo at 100% sharpness inside a delicate luxury framed editorial arch/window?
    # No! Soft feathered blend from pure clean plaster/sand gradient with gentle organic sand grain looks completely seamless!
    for i in range(fade_l):
        t = (i / fade_l) ** 1.4
        ext[:, hx + i, :] = row_bg_l * (1.0 - t) + h_arr[:, i, :] * t
    for i in range(fade_r):
        t = (i / fade_r) ** 1.4
        ext[:, hx + full_w - 1 - i, :] = row_bg_r * (1.0 - t) + h_arr[:, full_w - 1 - i, :] * t

    # Add subtle organic grain on wings so they blend seamlessly with photographic sand/plaster
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 2.2, (full_h, 1080, 1)).astype(np.float32)
    wing_m = np.ones((1, 1080, 1), dtype=np.float32)
    wing_m[0, hx + fade_l:hx + full_w - fade_r, 0] = 0.0
    ext = np.clip(ext + noise * wing_m, 0, 255)

    # Also build vertical extension seamlessly from the pure clean sand/wall tones (no mirrored dark shadows!)
    canvas[hy:hy + full_h, :, :] = ext

    top_col = np.median(ext[:12, :, :], axis=0)  # per-column top plaster color
    top_col_s = np.array(Image.fromarray(np.clip(top_col[None, :, :], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)))[0].astype(np.float32)
    canvas[:hy, :, :] = top_col_s[None, :, :]
    for i in range(28):
        t = i / 28.0
        canvas[hy + i, :, :] = top_col_s * (1.0 - t) * 0.4 + canvas[hy + i, :, :] * (1.0 - (1.0 - t) * 0.4)

    bot_h = 1920 - (hy + full_h)
    bot_col = np.median(ext[-16:, :, :], axis=0)
    bot_col_s = np.array(Image.fromarray(np.clip(bot_col[None, :, :], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18)))[0].astype(np.float32)
    canvas[hy + full_h:, :, :] = bot_col_s[None, :, :]
    seam_y = hy + full_h

    # Subtle blur band over top/bottom seams so transition is invisible
    full_im = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    blur_im = full_im.filter(ImageFilter.GaussianBlur(8))
    sm = np.zeros((1920, 1080), dtype=np.float32)
    for center_y, half in ((hy, 26), (seam_y, 28)):
        for dy in range(-half, half):
            yy = center_y + dy
            if 0 <= yy < 1920:
                sm[yy, :] = max(sm[yy, 0], 255.0 * (1.0 - abs(dy) / half))
    out_im = Image.composite(blur_im, full_im, Image.fromarray(sm.astype(np.uint8)))

    out_path = os.path.join(SCRATCH, "eros_sand_1080x1920_bg.jpg")
    out_im.save(out_path, quality=95)
    print(f"Saved seamless backdrop: {out_path} ({out_im.size})")
    return out_path


def to_data_uri(path: str, mime: str) -> str:
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")


def load_wordmark_svg() -> str:
    with open(WORDMARK_PATH, "r", encoding="utf-8") as f:
        svg = f.read()
    svg = svg.replace('width="520" height="100"', 'style="width:100%;height:auto;display:block;"')
    return svg


def build_html(bg_uri: str, wordmark_svg: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    background: #F4EFE7;
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    color: #1F1D1A;
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1920px;
    background-image: url('{bg_uri}');
    background-size: 1080px 1920px;
    background-position: center;
  }}
  /* Subtle warm alabaster veil at very top (behind logo/safe zone) so header pops crisply without hiding plaster texture */
  .top-scrim {{
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 520px;
    background: linear-gradient(180deg, rgba(251,249,245,0.88) 0%, rgba(251,249,245,0.72) 52%, rgba(251,249,245,0.30) 80%, rgba(251,249,245,0) 100%);
    pointer-events: none;
  }}
  /* Soft warm champagne-sand gradient scrim strictly BELOW the vanilla pods (y>=1225) for razor-sharp text legibility */
  .bottom-scrim {{
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 700px;
    background: linear-gradient(180deg, rgba(248,244,237,0) 0%, rgba(248,244,237,0.56) 14%, rgba(248,244,237,0.86) 34%, rgba(248,244,237,0.94) 68%, rgba(248,244,237,0.96) 100%);
    pointer-events: none;
  }}
  /* Header positioned strictly BELOW top 250px Story safe zone and cleanly ABOVE cap top (~484px) */
  .header-block {{
    position: absolute;
    top: 256px;
    left: 68px;
    right: 68px;
    z-index: 4;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }}
  .wordmark {{
    width: 585px;
  }}
  .house-row {{
    margin-top: 12px;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 4px;
    color: #5C554C;
    text-transform: uppercase;
  }}
  .house-row .sep {{ color: #B89768; margin: 0 8px; }}
  .name {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 76px;
    font-weight: 700;
    color: #1F1D1A;
    line-height: 0.94;
    margin-top: 2px;
  }}

  /* Notes, Pricing & Footer strictly BELOW vanilla pods (~1242px) and ABOVE bottom 280px Story safe zone (<=1640px) */
  .lower-panel {{
    position: absolute;
    top: 1272px;
    left: 68px;
    right: 68px;
    bottom: 288px;
    z-index: 4;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    text-align: center;
  }}
  .notes-block {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }}
  .section-label {{
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 3.2px;
    color: #156E78;
    text-transform: uppercase;
  }}
  .key-notes {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 46px;
    font-weight: 600;
    color: #1F1D1A;
    line-height: 1.08;
  }}
  .key-notes .dot {{ color: #B89768; margin: 0 6px; }}
  .pyr-inline {{
    font-size: 12.5px;
    color: #4E4740;
    letter-spacing: 0.3px;
    white-space: nowrap;
  }}
  .pyr-inline strong {{
    color: #7D746A;
    font-size: 10.5px;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    margin-right: 4px;
  }}
  .pyr-inline .dot {{ color: #B89768; margin: 0 7px; }}

  .pricing-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
    width: 100%;
    margin-top: 6px;
  }}
  .price-box {{
    position: relative;
    border: 1.25px solid #B89768;
    background: rgba(255, 255, 255, 0.78);
    backdrop-filter: blur(6px);
    padding: 19px 10px 17px;
    text-align: center;
    box-shadow: 0 8px 22px rgba(31, 29, 26, 0.06);
  }}
  .price-box::after {{
    content: "";
    position: absolute;
    left: 20px;
    right: 20px;
    bottom: 0;
    height: 2.5px;
    background: #156E78;
    opacity: 0.78;
  }}
  .p-vol {{
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 2.4px;
    color: #6E665D;
  }}
  .p-val {{
    font-size: 35px;
    font-weight: 700;
    color: #1F1D1A;
    margin-top: 5px;
    letter-spacing: -0.5px;
  }}
  .footer {{
    width: 100%;
    border-top: 1px solid rgba(184, 151, 104, 0.48);
    padding-top: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 24px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 2.2px;
    color: #4E4740;
    text-transform: uppercase;
  }}
  .trust-item {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
  }}
  .trust-item svg {{ color: #B89768; }}
  .sep {{ color: #B89768; }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="top-scrim"></div>
    <div class="bottom-scrim"></div>

    <div class="header-block">
      <div class="wordmark">{wordmark_svg}</div>
      <div class="house-row">VERSACE <span class="sep">·</span> EAU DE PARFUM</div>
      <h1 class="name">Eros</h1>
    </div>

    <div class="lower-panel">
      <div class="notes-block">
        <div class="section-label">Key Notes</div>
        <div class="key-notes">Mint <span class="dot">·</span> Candy Apple <span class="dot">·</span> Vanilla</div>
        <div class="pyr-inline">
          <strong>Top</strong> Mint, Candy Apple, Lemon <span class="dot">·</span>
          <strong>Heart</strong> Ambroxan, Geranium, Clary Sage <span class="dot">·</span>
          <strong>Base</strong> Vanilla, Cedarwood, Sandalwood
        </div>
      </div>

      <div class="pricing-grid">
        <div class="price-box"><div class="p-vol">3ML</div><div class="p-val">₱360</div></div>
        <div class="price-box"><div class="p-vol">5ML</div><div class="p-val">₱550</div></div>
        <div class="price-box"><div class="p-vol">10ML</div><div class="p-val">₱1,100</div></div>
      </div>

      <footer class="footer">
        <span class="trust-item"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg> Full Bottle Available</span>
        <span class="sep">·</span>
        <span class="trust-item">New &amp; Sealed</span>
        <span class="sep">·</span>
        <span class="trust-item"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg> 100% Authentic</span>
      </footer>
    </div>
  </div>
</body>
</html>"""


def main():
    bg_path = build_seamless_1080x1920_backdrop()
    bg_uri = to_data_uri(bg_path, "image/jpeg")
    wm = load_wordmark_svg()

    html_path = os.path.join(SCRATCH, "versace_eros_sand_test.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(build_html(bg_uri, wm))

    url = "file:///" + html_path.replace("\\", "/")
    cmd = [
        CHROME_EXE,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        "--virtual-time-budget=5000",
        "--window-size=1080,1920",
        f"--screenshot={OUT_PNG}",
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if not os.path.exists(OUT_PNG):
        raise RuntimeError(f"Chrome screenshot failed: {res.stderr}")
    with Image.open(OUT_PNG) as im:
        print(f"Rendered {OUT_PNG}: {im.size[0]}x{im.size[1]}")


if __name__ == "__main__":
    main()
