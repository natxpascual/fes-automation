import base64
import html
import os
import subprocess
import time
import numpy as np
from PIL import Image, ImageFilter

PROJECT_DIR = r"c:\Users\jlpas\OneDrive\Documents\04. Decant Project"
STUDIO_DIR = os.path.join(PROJECT_DIR, "assets", "studio")
WORDMARK_PATH = os.path.join(PROJECT_DIR, "assets", "logo-wordmark.svg")
OUT_1X1 = os.path.join(PROJECT_DIR, "cards", "1x1")
OUT_9X16 = os.path.join(PROJECT_DIR, "cards", "9x16")
SCRATCH = r"C:\Users\jlpas\.gemini\antigravity\brain\b1cea51d-5660-4d50-a516-02de2f803139\scratch\studio_final"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

os.makedirs(OUT_1X1, exist_ok=True)
os.makedirs(OUT_9X16, exist_ok=True)
os.makedirs(SCRATCH, exist_ok=True)

SCENTS = [
    {
        "slug": "khadlaj-island",
        "house": "KHADLAJ",
        "name": "Island",
        "concentration": "Extrait de Parfum",
        "key_notes": ["Coconut", "Pineapple", "Sandalwood"],
        "top": "Pineapple, Iris, Ginger",
        "heart": "Coconut, Woody Notes",
        "base": "Sandalwood, Tonka, Amber",
        "accent": "#1A6E62",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
    },
    {
        "slug": "khadlaj-island-vanilla-dunes",
        "house": "KHADLAJ",
        "name": "Island Vanilla Dunes",
        "concentration": "Extrait de Parfum",
        "key_notes": ["Cinnamon", "Vanilla", "Praline"],
        "top": "Cinnamon, Vanilla, Cardamom",
        "heart": "Orange Blossom, Bourbon, Guaiac",
        "base": "Praline, Amber, Musk",
        "accent": "#B05B2E",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
    },
    {
        "slug": "rayhaan-lion",
        "house": "RAYHAAN",
        "name": "Lion",
        "concentration": "Eau de Parfum",
        "key_notes": ["Pear", "Lavender", "Vanilla"],
        "top": "Pear, Lavender, Mint",
        "heart": "Cinnamon, Clary Sage",
        "base": "Vanilla, Amber, Cedar",
        "accent": "#9E7C3B",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
    },
    {
        "slug": "hawas-ice",
        "house": "RASASI",
        "name": "Hawas Ice",
        "concentration": "Eau de Parfum",
        "key_notes": ["Frozen Apple", "Lemon", "Star Anise"],
        "top": "Frozen Apple, Italian Lemon, Star Anise",
        "heart": "Iced Marine, Plum, Cardamom",
        "base": "Driftwood, Amber, Musk",
        "accent": "#5478A3",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
    },
    {
        "slug": "hawas-chrome",
        "house": "RASASI",
        "name": "Hawas Chrome",
        "concentration": "Eau de Parfum",
        "key_notes": ["Peach", "Mango", "Vanilla"],
        "top": "Peach, Sweet Orange, Yellow Fruits",
        "heart": "Mango, Passion Fruit, Aquatic Notes",
        "base": "Vanilla, Amber, Musk",
        "accent": "#6D757E",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
    },
    {
        "slug": "versace-eros",
        "house": "VERSACE",
        "name": "Eros",
        "concentration": "Eau de Parfum",
        "key_notes": ["Mint", "Candy Apple", "Vanilla"],
        "top": "Mint, Candy Apple, Lemon",
        "heart": "Ambroxan, Geranium, Clary Sage",
        "base": "Vanilla, Cedarwood, Sandalwood",
        "accent": "#156E78",
        "p3": "₱360", "p5": "₱550", "p10": "₱1,100",
    },
    {
        "slug": "versace-eros-flame",
        "house": "VERSACE",
        "name": "Eros Flame",
        "concentration": "Eau de Parfum",
        "key_notes": ["Mandarin", "Black Pepper", "Vanilla"],
        "top": "Chinotto, Mandarin, Black Pepper",
        "heart": "Rosemary, Pepperwood, Geranium",
        "base": "Vanilla, Tonka Bean, Texas Cedar",
        "accent": "#9E2126",
        "p3": "₱360", "p5": "₱550", "p10": "₱1,100",
    },
    {
        "slug": "afnan-supremacy-collectors-edition",
        "house": "AFNAN",
        "name": "Supremacy Collector's Edition",
        "concentration": "Eau de Parfum",
        "key_notes": ["Pineapple", "Bergamot", "Oakmoss"],
        "top": "Pineapple, Bergamot, White Flowers",
        "heart": "Orange Blossom, Birch, Amber",
        "base": "Oakmoss, Musk, Ambergris",
        "accent": "#4F5A52",
        "p3": "₱220", "p5": "₱350", "p10": "₱650",
    },
]

BOX_ICON = '''<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg>'''
SEAL_ICON = '''<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>'''


def to_data_uri(path: str, mime: str) -> str:
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")


def load_wordmark_svg() -> str:
    with open(WORDMARK_PATH, "r", encoding="utf-8") as f:
        svg = f.read()
    return svg.replace('width="520" height="100"', 'style="width:100%;height:auto;display:block;"')


def make_seamless_vertical_bg(src_path: str, target_w: int, target_h: int, width_keep_ratio: float, hy: int, out_path: str):
    """
    Crop a centered horizontal window (keeping full vertical height & ALL ingredients uncropped!)
    and seamlessly extend ONLY top plaster wall and bottom champagne sand vertically.
    Zero mirrored subjects, zero side seams, razor-sharp 2000px->1080px downscale!
    """
    src = Image.open(src_path).convert("RGB")
    sw, sh = src.size

    crop_w = int(round(sw * width_keep_ratio))
    x0 = (sw - crop_w) // 2
    cropped = src.crop((x0, 0, x0 + crop_w, sh))

    new_h = int(round(sh * (target_w / crop_w)))
    hero = cropped.resize((target_w, new_h), Image.Resampling.LANCZOS)
    h_arr = np.array(hero).astype(np.float32)

    canvas = np.zeros((target_h, target_w, 3), dtype=np.float32)

    # Smooth top plaster extension (y=0..hy)
    if hy > 0:
        top_row = np.median(h_arr[:14, :, :], axis=0)
        top_row_s = np.array(
            Image.fromarray(np.clip(top_row[None, :, :], 0, 255).astype(np.uint8))
            .filter(ImageFilter.GaussianBlur(16))
        )[0].astype(np.float32)
        canvas[:hy, :, :] = top_row_s[None, :, :]
        # Gently lift far-top wall very slightly for serene airy header
        grad = np.linspace(1.04, 1.00, hy)[:, None, None]
        canvas[:hy, :, :] = np.clip(canvas[:hy, :, :] * grad, 0, 255)

    # Place crisp hero (clipped safely if bottom exceeds canvas)
    y_end = min(target_h, hy + new_h)
    src_end = y_end - hy
    canvas[hy:y_end, :, :] = h_arr[:src_end, :, :]

    # Smooth bottom champagne-sand extension (y=hy+new_h..target_h)
    seam_bot = hy + new_h
    if seam_bot < target_h:
        bot_row = np.median(h_arr[-18:, :, :], axis=0)
        bot_row_s = np.array(
            Image.fromarray(np.clip(bot_row[None, :, :], 0, 255).astype(np.uint8))
            .filter(ImageFilter.GaussianBlur(20))
        )[0].astype(np.float32)
        canvas[seam_bot:, :, :] = bot_row_s[None, :, :]

    # Add delicate photographic film grain ONLY on extended top/bottom bands so transitions vanish
    rng = np.random.default_rng(19)
    grain = rng.normal(0, 1.8, (target_h, target_w, 1)).astype(np.float32)
    ext_mask = np.zeros((target_h, 1, 1), dtype=np.float32)
    if hy > 0:
        ext_mask[:hy, 0, 0] = 1.0
    if seam_bot < target_h:
        ext_mask[seam_bot:, 0, 0] = 1.0
    canvas = np.clip(canvas + grain * ext_mask, 0, 255)

    # Cosine blur feather directly over top & bottom seams
    full_im = Image.fromarray(canvas.astype(np.uint8))
    blur_im = full_im.filter(ImageFilter.GaussianBlur(10))
    sm = np.zeros((target_h, target_w), dtype=np.float32)
    for cy, half in ((hy, 26), (seam_bot, 30)):
        if 0 < cy < target_h:
            for dy in range(-half, half):
                yy = cy + dy
                if 0 <= yy < target_h:
                    sm[yy, :] = max(sm[yy, 0], 255.0 * (1.0 - abs(dy) / half))
    out_im = Image.composite(blur_im, full_im, Image.fromarray(sm.astype(np.uint8)))
    out_im.save(out_path, quality=94)


def build_html_1x1(scent: dict, bg_uri: str, wordmark_svg: str) -> str:
    long_title = len(scent["name"]) > 20
    title_size = "36px" if long_title else "44px"
    key_notes_html = " <span class='dot'>·</span> ".join(html.escape(n) for n in scent["key_notes"])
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
    height: 1080px;
    overflow: hidden;
    background: #F4EFE7;
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    color: #1F1D1A;
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1080px;
    background-image: url('{bg_uri}');
    background-size: 1080px 1080px;
    background-position: center;
  }}
  .top-scrim {{
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 245px;
    background: linear-gradient(180deg, rgba(251,249,245,0.92) 0%, rgba(251,249,245,0.74) 55%, rgba(251,249,245,0) 100%);
    pointer-events: none;
  }}
  .bottom-scrim {{
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 360px;
    background: linear-gradient(180deg, rgba(248,244,237,0) 0%, rgba(248,244,237,0.68) 20%, rgba(248,244,237,0.92) 48%, rgba(248,244,237,0.97) 100%);
    pointer-events: none;
  }}
  .header-block {{
    position: absolute;
    top: 16px;
    left: 60px;
    right: 60px;
    z-index: 4;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }}
  .wordmark {{ width: 400px; }}
  .house-row {{
    margin-top: 6px;
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 3.4px;
    color: #5C554C;
    text-transform: uppercase;
  }}
  .house-row .sep {{ color: #B89768; margin: 0 7px; }}
  .name {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: {title_size};
    font-weight: 700;
    color: #1F1D1A;
    line-height: 0.98;
    margin-top: 2px;
    white-space: nowrap;
  }}
  .lower-panel {{
    position: absolute;
    left: 56px;
    right: 56px;
    bottom: 22px;
    height: 300px;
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
    gap: 3px;
  }}
  .section-label {{
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 3px;
    color: {scent["accent"]};
    text-transform: uppercase;
  }}
  .key-notes {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 35px;
    font-weight: 600;
    color: #1F1D1A;
    line-height: 1.08;
  }}
  .key-notes .dot {{ color: #B89768; margin: 0 5px; }}
  .pyr-inline {{
    font-size: 11.5px;
    color: #4E4740;
    letter-spacing: 0.25px;
    white-space: nowrap;
  }}
  .pyr-inline strong {{
    color: #7D746A;
    font-size: 9.8px;
    letter-spacing: 1.6px;
    text-transform: uppercase;
    margin-right: 3px;
  }}
  .pyr-inline .dot {{ color: #B89768; margin: 0 6px; }}
  .pricing-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    width: 100%;
    max-width: 820px;
  }}
  .price-box {{
    position: relative;
    border: 1.2px solid #B89768;
    background: rgba(255, 255, 255, 0.84);
    padding: 13px 8px 12px;
    text-align: center;
    box-shadow: 0 6px 16px rgba(31, 29, 26, 0.05);
  }}
  .price-box::after {{
    content: "";
    position: absolute;
    left: 18px;
    right: 18px;
    bottom: 0;
    height: 2.5px;
    background: {scent["accent"]};
    opacity: 0.8;
  }}
  .p-vol {{
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2.2px;
    color: #6E665D;
  }}
  .p-val {{
    font-size: 29px;
    font-weight: 700;
    color: #1F1D1A;
    margin-top: 3px;
    letter-spacing: -0.4px;
  }}
  .footer {{
    width: 100%;
    border-top: 1px solid rgba(184, 151, 104, 0.45);
    padding-top: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 22px;
    font-size: 11.5px;
    font-weight: 600;
    letter-spacing: 2.1px;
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
      <div class="house-row">{html.escape(scent["house"])} <span class="sep">·</span> {html.escape(scent["concentration"])}</div>
      <h1 class="name">{html.escape(scent["name"])}</h1>
    </div>

    <div class="lower-panel">
      <div class="notes-block">
        <div class="section-label">Key Notes</div>
        <div class="key-notes">{key_notes_html}</div>
        <div class="pyr-inline">
          <strong>Top</strong> {html.escape(scent["top"])} <span class="dot">·</span>
          <strong>Heart</strong> {html.escape(scent["heart"])} <span class="dot">·</span>
          <strong>Base</strong> {html.escape(scent["base"])}
        </div>
      </div>

      <div class="pricing-grid">
        <div class="price-box"><div class="p-vol">3ML</div><div class="p-val">{scent["p3"]}</div></div>
        <div class="price-box"><div class="p-vol">5ML</div><div class="p-val">{scent["p5"]}</div></div>
        <div class="price-box"><div class="p-vol">10ML</div><div class="p-val">{scent["p10"]}</div></div>
      </div>

      <footer class="footer">
        <span class="trust-item">{BOX_ICON} Full Bottle Available</span>
        <span class="sep">·</span>
        <span class="trust-item">New &amp; Sealed</span>
        <span class="sep">·</span>
        <span class="trust-item">{SEAL_ICON} 100% Authentic</span>
      </footer>
    </div>
  </div>
</body>
</html>"""


def build_html_9x16(scent: dict, bg_uri: str, wordmark_svg: str) -> str:
    long_title = len(scent["name"]) > 20
    title_size = "54px" if long_title else ("64px" if len(scent["name"]) > 13 else "76px")
    key_notes_html = " <span class='dot'>·</span> ".join(html.escape(n) for n in scent["key_notes"])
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
  .top-scrim {{
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 540px;
    background: linear-gradient(180deg, rgba(251,249,245,0.90) 0%, rgba(251,249,245,0.72) 55%, rgba(251,249,245,0.22) 82%, rgba(251,249,245,0) 100%);
    pointer-events: none;
  }}
  .bottom-scrim {{
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 700px;
    background: linear-gradient(180deg, rgba(248,244,237,0) 0%, rgba(248,244,237,0.58) 14%, rgba(248,244,237,0.88) 34%, rgba(248,244,237,0.95) 68%, rgba(248,244,237,0.97) 100%);
    pointer-events: none;
  }}
  .header-block {{
    position: absolute;
    top: 256px;
    left: 60px;
    right: 60px;
    z-index: 4;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }}
  .wordmark {{ width: 585px; }}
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
    font-size: {title_size};
    font-weight: 700;
    color: #1F1D1A;
    line-height: 0.96;
    margin-top: 2px;
  }}
  .lower-panel {{
    position: absolute;
    top: 1265px;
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
    color: {scent["accent"]};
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
    background: rgba(255, 255, 255, 0.82);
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
    background: {scent["accent"]};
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
      <div class="house-row">{html.escape(scent["house"])} <span class="sep">·</span> {html.escape(scent["concentration"])}</div>
      <h1 class="name">{html.escape(scent["name"])}</h1>
    </div>

    <div class="lower-panel">
      <div class="notes-block">
        <div class="section-label">Key Notes</div>
        <div class="key-notes">{key_notes_html}</div>
        <div class="pyr-inline">
          <strong>Top</strong> {html.escape(scent["top"])} <span class="dot">·</span>
          <strong>Heart</strong> {html.escape(scent["heart"])} <span class="dot">·</span>
          <strong>Base</strong> {html.escape(scent["base"])}
        </div>
      </div>

      <div class="pricing-grid">
        <div class="price-box"><div class="p-vol">3ML</div><div class="p-val">{scent["p3"]}</div></div>
        <div class="price-box"><div class="p-vol">5ML</div><div class="p-val">{scent["p5"]}</div></div>
        <div class="price-box"><div class="p-vol">10ML</div><div class="p-val">{scent["p10"]}</div></div>
      </div>

      <footer class="footer">
        <span class="trust-item">{BOX_ICON} Full Bottle Available</span>
        <span class="sep">·</span>
        <span class="trust-item">New &amp; Sealed</span>
        <span class="sep">·</span>
        <span class="trust-item">{SEAL_ICON} 100% Authentic</span>
      </footer>
    </div>
  </div>
</body>
</html>"""


def render_png(html_path: str, out_png: str, w: int, h: int):
    url = "file:///" + html_path.replace("\\", "/")
    cmd = [
        CHROME_EXE,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        "--virtual-time-budget=5000",
        f"--window-size={w},{h}",
        f"--screenshot={out_png}",
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if not os.path.exists(out_png):
        raise RuntimeError(f"Chrome screenshot failed for {out_png}: {res.stderr}")
    with Image.open(out_png) as im:
        actual = im.size
    if actual != (w, h):
        print(f"  WARNING {os.path.basename(out_png)}: {actual} != ({w}, {h})")
    else:
        print(f"  OK {os.path.basename(out_png)} ({actual[0]}x{actual[1]})")


def main():
    wm = load_wordmark_svg()
    t0 = time.time()
    for scent in SCENTS:
        slug = scent["slug"]
        src_path = os.path.join(STUDIO_DIR, f"{slug}-studio.jpg")

        # 1:1 Feed (1080x1080): keep 92% width (1840x1125 -> 1080x660), placed at hy=124 (y=124..784)
        bg1 = os.path.join(SCRATCH, f"{slug}_bg_1x1.jpg")
        make_seamless_vertical_bg(src_path, 1080, 1080, width_keep_ratio=0.92, hy=124, out_path=bg1)
        h1 = os.path.join(SCRATCH, f"{slug}_1x1.html")
        with open(h1, "w", encoding="utf-8") as f:
            f.write(build_html_1x1(scent, to_data_uri(bg1, "image/jpeg"), wm))
        render_png(h1, os.path.join(OUT_1X1, f"{slug}.png"), 1080, 1080)

        # 9:16 Story (1080x1920): keep 78% width (1560x1125 -> 1080x779), placed at hy=468 (y=468..1247)
        bg2 = os.path.join(SCRATCH, f"{slug}_bg_9x16.jpg")
        make_seamless_vertical_bg(src_path, 1080, 1920, width_keep_ratio=0.78, hy=468, out_path=bg2)
        h2 = os.path.join(SCRATCH, f"{slug}_9x16.html")
        with open(h2, "w", encoding="utf-8") as f:
            f.write(build_html_9x16(scent, to_data_uri(bg2, "image/jpeg"), wm))
        render_png(h2, os.path.join(OUT_9X16, f"{slug}.png"), 1080, 1920)

    print(f"Done! Rendered all 16 studio cards in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
