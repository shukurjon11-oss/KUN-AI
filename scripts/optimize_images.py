"""Rasmlarni optimallashtirish: maksimal 1200 px, progressiv JPEG, 82 sifat."""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "frontend" / "public" / "assets" / "images"
MAX_WIDTH = 1080
QUALITY = 74


def main():
    total_before = 0
    total_after = 0
    for path in sorted(IMAGES.glob("*.jpg")):
        before = path.stat().st_size
        total_before += before
        image = Image.open(path).convert("RGB")
        if image.width > MAX_WIDTH:
            height = round(image.height * MAX_WIDTH / image.width)
            image = image.resize((MAX_WIDTH, height), Image.LANCZOS)
        image.save(path, "JPEG", quality=QUALITY, optimize=True, progressive=True)
        after = path.stat().st_size
        total_after += after
        print(f"{path.name}: {before // 1024} KB -> {after // 1024} KB")
    print(f"Jami: {total_before // 1024} KB -> {total_after // 1024} KB")


if __name__ == "__main__":
    main()
