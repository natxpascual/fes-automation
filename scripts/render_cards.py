import base64
import html
import os
import subprocess
import time
from PIL import Image

PROJECT_DIR = r"c:\Users\jlpas\OneDrive\Documents\04. Decant Project"
BOTTLES_DIR = os.path.join(PROJECT_DIR, "assets", "bottles")
ING_DIR = os.path.join(PROJECT_DIR, "assets", "ingredients")
TRAVERTINE_PATH = os.path.join(PROJECT_DIR, "assets", "travertine-surface.jpg")
WORDMARK_PATH = os.path.join(PROJECT_DIR, "assets", "logo-wordmark.svg")
OUT_1X1 = os.path.join(PROJECT_DIR, "cards", "1x1")
OUT_9X16 = os.path.join(PROJECT_DIR, "cards", "9x16")
SCRATCH_HTML = r"C:\Users\jlpas\.gemini\antigravity\brain\b1cea51d-5660-4d50-a516-02de2f803139\scratch\cards_html"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

os.makedirs(OUT_1X1, exist_ok=True)
os.makedirs(OUT_9X16, exist_ok=True)
os.makedirs(SCRATCH_HTML, exist_ok=True)

# Per-scent ingredient sizing/tucking so logos remain 100% unobstructed!
SCENTS = [
    {
        "slug": "khadlaj-island",
        "house": "KHADLAJ",
        "name": "Island",
        "concentration": "Extrait de Parfum",
        "family": "Tropical · Woody",
        "key_notes": ["Coconut", "Pineapple", "Sandalwood"],
        "top": "Pineapple, Iris, Ginger",
        "heart": "Coconut, Woody Notes",
        "base": "Sandalwood, Tonka, Amber",
        "accent": "#1A6E62",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
        # Tuck ingredients cleanly around slim bottle base
        "l_w9": 230, "r_w9": 250, "l_x9": 248, "r_x9": 225, "l_z9": 2, "r_z9": 4,
        "l_w1": 152, "r_w1": 168, "l_x1": 48,  "r_x1": 36,
    },
    {
        "slug": "khadlaj-island-vanilla-dunes",
        "house": "KHADLAJ",
        "name": "Island Vanilla Dunes",
        "concentration": "Extrait de Parfum",
        "family": "Gourmand · Spicy",
        "key_notes": ["Cinnamon", "Vanilla", "Praline"],
        "top": "Cinnamon, Vanilla, Cardamom",
        "heart": "Orange Blossom, Bourbon, Guaiac",
        "base": "Praline, Amber, Musk",
        "accent": "#B05B2E",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
        "l_w9": 245, "r_w9": 210, "l_x9": 235, "r_x9": 250, "l_z9": 4, "r_z9": 4,
        "l_w1": 160, "r_w1": 140, "l_x1": 38,  "r_x1": 48,
    },
    {
        "slug": "rayhaan-lion",
        "house": "RAYHAAN",
        "name": "Lion",
        "concentration": "Eau de Parfum",
        "family": "Sweet · Aromatic",
        "key_notes": ["Pear", "Lavender", "Vanilla"],
        "top": "Pear, Lavender, Mint",
        "heart": "Cinnamon, Clary Sage",
        "base": "Vanilla, Amber, Cedar",
        "accent": "#9E7C3B",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
        "l_w9": 175, "r_w9": 240, "l_x9": 220, "r_x9": 195, "l_z9": 2, "r_z9": 4,
        "l_w1": 122, "r_w1": 162, "l_x1": 42,  "r_x1": 22,
    },
    {
        "slug": "hawas-ice",
        "house": "RASASI",
        "name": "Hawas Ice",
        "concentration": "Eau de Parfum",
        "family": "Fresh · Aquatic",
        "key_notes": ["Frozen Apple", "Lemon", "Star Anise"],
        "top": "Frozen Apple, Italian Lemon, Star Anise",
        "heart": "Iced Marine, Plum, Cardamom",
        "base": "Driftwood, Amber, Musk",
        "accent": "#5478A3",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
        "l_w9": 225, "r_w9": 205, "l_x9": 215, "r_x9": 225, "l_z9": 2, "r_z9": 4,
        "l_w1": 155, "r_w1": 140, "l_x1": 36,  "r_x1": 42,
    },
    {
        "slug": "hawas-chrome",
        "house": "RASASI",
        "name": "Hawas Chrome",
        "concentration": "Eau de Parfum",
        "family": "Fruity · Fresh",
        "key_notes": ["Peach", "Mango", "Vanilla"],
        "top": "Peach, Sweet Orange, Yellow Fruits",
        "heart": "Mango, Passion Fruit, Aquatic Notes",
        "base": "Vanilla, Amber, Musk",
        "accent": "#6D757E",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
        "l_w9": 245, "r_w9": 230, "l_x9": 198, "r_x9": 205, "l_z9": 4, "r_z9": 4,
        "l_w1": 168, "r_w1": 156, "l_x1": 28,  "r_x1": 28,
    },
    {
        "slug": "versace-eros",
        "house": "VERSACE",
        "name": "Eros",
        "concentration": "Eau de Parfum",
        "family": "Fresh · Oriental",
        "key_notes": ["Mint", "Candy Apple", "Vanilla"],
        "top": "Mint, Candy Apple, Lemon",
        "heart": "Ambroxan, Geranium, Clary Sage",
        "base": "Vanilla, Cedarwood, Sandalwood",
        "accent": "#156E78",
        "p3": "₱360", "p5": "₱550", "p10": "₱1,100",
        "l_w9": 225, "r_w9": 200, "l_x9": 165, "r_x9": 170, "l_z9": 4, "r_z9": 4,
        "l_w1": 150, "r_w1": 138, "l_x1": 18,  "r_x1": 20,
    },
    {
        "slug": "versace-eros-flame",
        "house": "VERSACE",
        "name": "Eros Flame",
        "concentration": "Eau de Parfum",
        "family": "Woody · Spicy",
        "key_notes": ["Mandarin", "Black Pepper", "Vanilla"],
        "top": "Chinotto, Mandarin, Black Pepper",
        "heart": "Rosemary, Pepperwood, Geranium",
        "base": "Vanilla, Tonka Bean, Texas Cedar",
        "accent": "#9E2126",
        "p3": "₱360", "p5": "₱550", "p10": "₱1,100",
        "l_w9": 205, "r_w9": 225, "l_x9": 172, "r_x9": 168, "l_z9": 2, "r_z9": 4,
        "l_w1": 142, "r_w1": 154, "l_x1": 26,  "r_x1": 16,
    },
    {
        "slug": "afnan-supremacy-collectors-edition",
        "house": "AFNAN",
        "name": "Supremacy Collector's Edition",
        "concentration": "Eau de Parfum",
        "family": "Chypre · Fruity",
        "key_notes": ["Pineapple", "Bergamot", "Oakmoss"],
        "top": "Pineapple, Bergamot, White Flowers",
        "heart": "Orange Blossom, Birch, Amber",
        "base": "Oakmoss, Musk, Ambergris",
        "accent": "#4F5A52",
        "p3": "₱135", "p5": "₱215", "p10": "₱375",
        "l_w9": 220, "r_w9": 225, "l_x9": 205, "r_x9": 200, "l_z9": 2, "r_z9": 4,
        "l_w1": 150, "r_w1": 152, "l_x1": 34,  "r_x1": 30,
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
    svg = svg.replace('width="520" height="100"', 'style="width:100%;height:auto;display:block;"')
    return svg


def hex_to_rgb(h: str):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def build_html_1x1(scent: dict, wordmark_svg: str, b_uri: str, l_uri: str, r_uri: str, trav_uri: str) -> str:
    ar, ag, ab = hex_to_rgb(scent["accent"])
    long_title = len(scent["name"]) > 20
    title_size = "42px" if long_title else ("50px" if len(scent["name"]) > 13 else "60px")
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
    background: #F7F4EF;
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    color: #1F1D1A;
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1080px;
    background: linear-gradient(160deg, #FCFBF8 0%, #F7F4EF 58%, #EEE8DE 100%);
    padding: 40px 46px 36px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .frame-outer {{
    position: absolute;
    inset: 20px;
    border: 1px solid rgba(184, 151, 104, 0.55);
    pointer-events: none;
    z-index: 10;
  }}
  .header {{
    position: relative;
    z-index: 5;
    display: flex;
    justify-content: center;
    padding-bottom: 10px;
    border-bottom: 1px solid rgba(184, 151, 104, 0.35);
  }}
  .wordmark {{
    width: 500px;
  }}
  .body {{
    position: relative;
    z-index: 5;
    flex: 1;
    display: grid;
    grid-template-columns: 0.90fr 1.10fr;
    gap: 28px;
    align-items: center;
    padding: 18px 0 16px;
  }}
  .left {{
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 20px;
    padding-left: 4px;
  }}
  .family-pill {{
    display: inline-flex;
    align-self: flex-start;
    padding: 6px 13px;
    border: 1px solid rgba({ar},{ag},{ab},0.42);
    background: rgba({ar},{ag},{ab},0.07);
    color: {scent["accent"]};
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 2.2px;
    text-transform: uppercase;
    border-radius: 2px;
  }}
  .title-block {{
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .house {{
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 4px;
    color: #6E665D;
    text-transform: uppercase;
  }}
  .name {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: {title_size};
    font-weight: 700;
    line-height: 0.98;
    color: #1F1D1A;
  }}
  .conc {{
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 2.4px;
    color: #8A8176;
    text-transform: uppercase;
    margin-top: 3px;
  }}
  .rule {{
    width: 60px;
    height: 1.5px;
    background: #B89768;
  }}
  .notes-block {{
    display: flex;
    flex-direction: column;
    gap: 7px;
  }}
  .section-label {{
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 2.6px;
    color: {scent["accent"]};
    text-transform: uppercase;
  }}
  .key-notes {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 28px;
    font-weight: 600;
    line-height: 1.15;
    color: #1F1D1A;
  }}
  .key-notes .dot {{
    color: #B89768;
    margin: 0 3px;
  }}
  .pyramid {{
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-top: 4px;
    padding-top: 10px;
    border-top: 1px solid rgba(184, 151, 104, 0.30);
  }}
  .pyr-row {{
    display: grid;
    grid-template-columns: 56px 1fr;
    align-items: baseline;
    font-size: 12px;
    line-height: 1.38;
  }}
  .pyr-k {{
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: 1.6px;
    color: #8A8176;
    text-transform: uppercase;
  }}
  .pyr-v {{
    color: #3E3934;
    font-weight: 500;
  }}
  .pricing-block {{
    display: flex;
    flex-direction: column;
    gap: 9px;
  }}
  .pricing-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }}
  .price-box {{
    position: relative;
    border: 1px solid #B89768;
    background: rgba(255, 255, 255, 0.72);
    padding: 13px 6px 12px;
    text-align: center;
    box-shadow: 0 6px 16px rgba(31, 29, 26, 0.04);
  }}
  .price-box::after {{
    content: "";
    position: absolute;
    left: 12px;
    right: 12px;
    bottom: 0;
    height: 2px;
    background: {scent["accent"]};
    opacity: 0.75;
  }}
  .p-vol {{
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #6E665D;
  }}
  .p-val {{
    font-size: 24px;
    font-weight: 700;
    color: #1F1D1A;
    margin-top: 4px;
    letter-spacing: -0.4px;
  }}

  /* Right Sunlit Travertine Studio Window */
  .studio {{
    position: relative;
    height: 752px;
    width: 100%;
    overflow: hidden;
    border: 1px solid rgba(184, 151, 104, 0.35);
    background:
      radial-gradient(ellipse at 25% 15%, rgba(255,255,255,0.65) 0%, transparent 55%),
      radial-gradient(circle at 55% 42%, rgba({ar},{ag},{ab},0.10) 0%, transparent 52%),
      linear-gradient(155deg, #ECE9E2 0%, #E5E0D7 65%, #DDD6CA 100%);
    box-shadow: inset 0 0 40px rgba(31, 29, 26, 0.04);
  }}
  /* Subtle warm sunlight beam across back wall like mockup */
  .sunbeam {{
    position: absolute;
    inset: 0;
    background: linear-gradient(122deg, transparent 15%, rgba(255,252,245,0.42) 34%, transparent 52%);
    pointer-events: none;
    z-index: 1;
  }}
  .travertine {{
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 220px;
    background-image: url('{trav_uri}');
    background-size: cover;
    background-position: center top;
    border-top: 1px solid rgba(255, 255, 255, 0.65);
    box-shadow: 0 -8px 20px rgba(60, 50, 38, 0.06);
    z-index: 1;
  }}
  .stage-group {{
    position: absolute;
    inset: 0;
    z-index: 2;
  }}
  /* Ground contact shadows cast slightly down-right from top-left sunlight */
  .bottle-shadow {{
    position: absolute;
    bottom: 108px;
    left: 52%;
    transform: translateX(-46%);
    width: 245px;
    height: 26px;
    border-radius: 50%;
    background: radial-gradient(ellipse at center, rgba(31, 26, 20, 0.34) 0%, rgba(31, 26, 20, 0.12) 55%, transparent 80%);
    filter: blur(5px);
    z-index: 2;
  }}
  .bottle-img {{
    position: absolute;
    bottom: 112px;
    left: 50%;
    transform: translateX(-50%);
    max-width: 295px;
    max-height: 495px;
    object-fit: contain;
    z-index: 3;
    filter: drop-shadow(16px 14px 20px rgba(45, 38, 30, 0.22));
  }}
  .ing-left {{
    position: absolute;
    bottom: 92px;
    left: {scent["l_x1"]}px;
    width: {scent["l_w1"]}px;
    height: auto;
    z-index: 2;
    filter: drop-shadow(10px 10px 12px rgba(45, 38, 30, 0.25));
  }}
  .ing-right {{
    position: absolute;
    bottom: 84px;
    right: {scent["r_x1"]}px;
    width: {scent["r_w1"]}px;
    height: auto;
    z-index: 2;
    filter: drop-shadow(12px 10px 13px rgba(45, 38, 30, 0.26));
  }}
  .footer {{
    position: relative;
    z-index: 5;
    border-top: 1px solid rgba(184, 151, 104, 0.42);
    padding-top: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 26px;
    font-size: 11.5px;
    font-weight: 600;
    letter-spacing: 2.2px;
    color: #5C554D;
    text-transform: uppercase;
  }}
  .trust-item {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
  }}
  .trust-item svg {{
    color: #B89768;
  }}
  .sep {{
    color: #B89768;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="frame-outer"></div>

    <header class="header">
      <div class="wordmark">{wordmark_svg}</div>
    </header>

    <main class="body">
      <section class="left">
        <div class="family-pill">{html.escape(scent["family"])}</div>
        <div class="title-block">
          <div class="house">{html.escape(scent["house"])}</div>
          <h1 class="name">{html.escape(scent["name"])}</h1>
          <div class="conc">{html.escape(scent["concentration"])}</div>
        </div>
        <div class="rule"></div>
        <div class="notes-block">
          <div class="section-label">Key Notes</div>
          <div class="key-notes">{key_notes_html}</div>
          <div class="pyramid">
            <div class="pyr-row"><span class="pyr-k">Top</span><span class="pyr-v">{html.escape(scent["top"])}</span></div>
            <div class="pyr-row"><span class="pyr-k">Heart</span><span class="pyr-v">{html.escape(scent["heart"])}</span></div>
            <div class="pyr-row"><span class="pyr-k">Base</span><span class="pyr-v">{html.escape(scent["base"])}</span></div>
          </div>
        </div>
        <div class="pricing-block">
          <div class="section-label" style="color:#6E665D;">Decant Sizes</div>
          <div class="pricing-grid">
            <div class="price-box"><div class="p-vol">3ML</div><div class="p-val">{scent["p3"]}</div></div>
            <div class="price-box"><div class="p-vol">5ML</div><div class="p-val">{scent["p5"]}</div></div>
            <div class="price-box"><div class="p-vol">10ML</div><div class="p-val">{scent["p10"]}</div></div>
          </div>
        </div>
      </section>

      <section class="studio">
        <div class="sunbeam"></div>
        <div class="travertine"></div>
        <div class="stage-group">
          <div class="bottle-shadow"></div>
          <img class="ing-left" src="{l_uri}" alt="" />
          <img class="bottle-img" src="{b_uri}" alt="{html.escape(scent['house'] + ' ' + scent['name'])}" />
          <img class="ing-right" src="{r_uri}" alt="" />
        </div>
      </section>
    </main>

    <footer class="footer">
      <span class="trust-item">{BOX_ICON} Full Bottle Available</span>
      <span class="sep">·</span>
      <span class="trust-item">New &amp; Sealed</span>
      <span class="sep">·</span>
      <span class="trust-item">{SEAL_ICON} 100% Authentic</span>
    </footer>
  </div>
</body>
</html>"""


def build_html_9x16(scent: dict, wordmark_svg: str, b_uri: str, l_uri: str, r_uri: str, trav_uri: str) -> str:
    ar, ag, ab = hex_to_rgb(scent["accent"])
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
    background: #F7F4EF;
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    color: #1F1D1A;
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1920px;
    background: #FBF9F5;
  }}
  /* Full-bleed Studio Scene (sits strictly inside Story 250px top / 280px bottom safe zones) */
  .studio-wall {{
    position: absolute;
    top: 240px;
    left: 0;
    right: 0;
    height: 920px;
    background:
      radial-gradient(ellipse at 20% 10%, rgba(255,255,255,0.72) 0%, transparent 55%),
      radial-gradient(circle at 50% 62%, rgba({ar},{ag},{ab},0.10) 0%, transparent 52%),
      linear-gradient(155deg, #ECE8E1 0%, #E4DFD6 65%, #DBD4C8 100%);
    overflow: hidden;
  }}
  .sunbeam {{
    position: absolute;
    inset: 0;
    background: linear-gradient(125deg, transparent 10%, rgba(255,252,244,0.44) 30%, transparent 50%);
    pointer-events: none;
  }}
  .header-block {{
    position: relative;
    z-index: 6;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding-top: 42px;
    text-align: center;
  }}
  .wordmark {{
    width: 590px;
  }}
  .house-row {{
    margin-top: 16px;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 4px;
    color: #6E665D;
    text-transform: uppercase;
  }}
  .house-row .sep {{ color: #B89768; margin: 0 8px; }}
  .name {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: {title_size};
    font-weight: 700;
    color: #1F1D1A;
    line-height: 0.98;
    margin-top: 4px;
  }}
  /* Honed Travertine Stone Ledge extending cleanly across the bottom of the studio hero */
  .travertine-band {{
    position: absolute;
    top: 1020px;
    left: 0;
    right: 0;
    height: 640px;
    background-image: url('{trav_uri}');
    background-size: cover;
    background-position: center top;
    border-top: 1.5px solid rgba(255, 255, 255, 0.72);
    box-shadow: 0 -10px 24px rgba(60, 50, 38, 0.06);
    z-index: 1;
  }}
  /* Soft alabaster fade at the bottom so text reads crisply while staying on warm stone */
  .travertine-fade {{
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(251,249,245,0) 0%, rgba(251,249,245,0.22) 32%, rgba(251,249,245,0.78) 68%, rgba(251,249,245,0.98) 98%);
  }}
  /* Hero Bottle + Flanking Natural Ingredients seated directly on the Travertine Ledge */
  .hero-stage {{
    position: absolute;
    top: 520px;
    left: 0;
    right: 0;
    height: 685px;
    z-index: 3;
  }}
  .bottle-shadow {{
    position: absolute;
    bottom: 66px;
    left: 52%;
    transform: translateX(-46%);
    width: 340px;
    height: 30px;
    border-radius: 50%;
    background: radial-gradient(ellipse at center, rgba(31, 26, 20, 0.34) 0%, rgba(31, 26, 20, 0.12) 55%, transparent 80%);
    filter: blur(6px);
    z-index: 2;
  }}
  .bottle-img {{
    position: absolute;
    bottom: 72px;
    left: 50%;
    transform: translateX(-50%);
    max-width: 410px;
    max-height: 585px;
    object-fit: contain;
    z-index: 3;
    filter: drop-shadow(20px 18px 26px rgba(45, 38, 30, 0.24));
  }}
  .ing-left {{
    position: absolute;
    bottom: 48px;
    left: {scent["l_x9"]}px;
    width: {scent["l_w9"]}px;
    height: auto;
    z-index: 2;
    filter: drop-shadow(12px 12px 14px rgba(45, 38, 30, 0.26));
  }}
  .ing-right {{
    position: absolute;
    bottom: 40px;
    right: {scent["r_x9"]}px;
    width: {scent["r_w9"]}px;
    height: auto;
    z-index: 2;
    filter: drop-shadow(14px 12px 15px rgba(45, 38, 30, 0.28));
  }}

  /* Editorial Notes + Pricing + Trust Zone (strictly ABOVE bottom 280px safe zone!) */
  .lower-panel {{
    position: absolute;
    top: 1205px;
    left: 68px;
    right: 68px;
    bottom: 290px;
    z-index: 6;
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
    gap: 8px;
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
    color: #5E564E;
    letter-spacing: 0.3px;
    max-width: 920px;
    white-space: nowrap;
  }}
  .pyr-inline strong {{
    color: #8A8176;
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
    margin-top: 8px;
  }}
  .price-box {{
    position: relative;
    border: 1.25px solid #B89768;
    background: rgba(255, 255, 255, 0.86);
    padding: 20px 10px 18px;
    text-align: center;
    box-shadow: 0 8px 20px rgba(31, 29, 26, 0.05);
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
    border-top: 1px solid rgba(184, 151, 104, 0.42);
    padding-top: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 24px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 2.2px;
    color: #5C554D;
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
    <div class="studio-wall">
      <div class="sunbeam"></div>
      <div class="header-block">
        <div class="wordmark">{wordmark_svg}</div>
        <div class="house-row">{html.escape(scent["house"])} <span class="sep">·</span> {html.escape(scent["concentration"])}</div>
        <h1 class="name">{html.escape(scent["name"])}</h1>
      </div>
    </div>

    <div class="travertine-band">
      <div class="travertine-fade"></div>
    </div>

    <div class="hero-stage">
      <div class="bottle-shadow"></div>
      <img class="ing-left" src="{l_uri}" alt="" />
      <img class="bottle-img" src="{b_uri}" alt="{html.escape(scent['house'] + ' ' + scent['name'])}" />
      <img class="ing-right" src="{r_uri}" alt="" />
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
        raise RuntimeError(f"Failed rendering {out_png}: {res.stderr}")
    with Image.open(out_png) as im:
        actual = im.size
    if actual != (w, h):
        print(f"  WARNING {os.path.basename(out_png)} size={actual}, expected=({w},{h})")
    else:
        print(f"  OK {os.path.basename(out_png)} ({actual[0]}x{actual[1]})")


def main():
    wordmark_svg = load_wordmark_svg()
    trav_uri = to_data_uri(TRAVERTINE_PATH, "image/jpeg")

    t0 = time.time()
    for scent in SCENTS:
        slug = scent["slug"]
        b_uri = to_data_uri(os.path.join(BOTTLES_DIR, f"{slug}.png"), "image/png")
        l_uri = to_data_uri(os.path.join(ING_DIR, f"{slug}-left.png"), "image/png")
        r_uri = to_data_uri(os.path.join(ING_DIR, f"{slug}-right.png"), "image/png")

        h1 = os.path.join(SCRATCH_HTML, f"{slug}_1x1.html")
        with open(h1, "w", encoding="utf-8") as f:
            f.write(build_html_1x1(scent, wordmark_svg, b_uri, l_uri, r_uri, trav_uri))
        render_png(h1, os.path.join(OUT_1X1, f"{slug}.png"), 1080, 1080)

        h2 = os.path.join(SCRATCH_HTML, f"{slug}_9x16.html")
        with open(h2, "w", encoding="utf-8") as f:
            f.write(build_html_9x16(scent, wordmark_svg, b_uri, l_uri, r_uri, trav_uri))
        render_png(h2, os.path.join(OUT_9X16, f"{slug}.png"), 1080, 1920)

    print(f"Done! Rendered 16 studio PNG cards in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
