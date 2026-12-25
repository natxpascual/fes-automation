"""Convert 9x16 PNG cards in cards/9x16/ to optimized 1080x1920 JPEGs for Instagram Stories."""

from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "cards" / "9x16"
OUT_DIR = ROOT / "cards" / "9x16_jpg"
TARGET_SIZE = (1080, 1920)


def convert_all(quality: int = 92) -> list[Path]:
    """Convert all PNGs in SRC_DIR to RGB JPEGs in OUT_DIR."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    png_files = sorted(SRC_DIR.glob("*.png"))
    if not png_files:
        raise FileNotFoundError(f"No PNG files found in {SRC_DIR}")

    outputs: list[Path] = []
    for src in png_files:
        dst = OUT_DIR / f"{src.stem}.jpg"
        with Image.open(src) as img:
            rgb = img.convert("RGB")
            if rgb.size != TARGET_SIZE:
                rgb = rgb.resize(TARGET_SIZE, Image.Resampling.LANCZOS)
            rgb.save(dst, format="JPEG", quality=quality, optimize=True)
        outputs.append(dst)
        size_kb = dst.stat().st_size / 1024
        print(f"Saved {dst.relative_to(ROOT)} ({TARGET_SIZE[0]}x{TARGET_SIZE[1]}, {size_kb:.1f} KB)")
    return outputs


if __name__ == "__main__":
    convert_all()
