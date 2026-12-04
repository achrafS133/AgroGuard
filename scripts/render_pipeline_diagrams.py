"""Bake Eraser-style pipeline PNGs with colored vendor logos (readable on GitHub dark mode)."""

from __future__ import annotations

import io
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "architecture"
ICONS = ROOT / "docs" / "architecture" / "icons"
FONT = ImageFont.load_default()


def fetch_simple_icon(slug: str, hex_color: str, size: int = 36) -> Image.Image:
    url = f"https://cdn.simpleicons.org/{slug}/{hex_color.lstrip('#')}"
    request = urllib.request.Request(url, headers={"User-Agent": "AgroGuard-docs/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            image = Image.open(io.BytesIO(response.read())).convert("RGBA")
            return image.resize((size, size), Image.Resampling.LANCZOS)
    except Exception:
        # Fallback: brand tile (still readable on GitHub dark mode)
        return make_badge(slug[:3].upper(), hex_color, size)


def make_badge(text: str, bg: str, size: int = 36) -> Image.Image:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    r = int(bg[1:3], 16), int(bg[3:5], 16), int(bg[5:7], 16)
    draw.rounded_rectangle((0, 0, size, size), radius=8, fill=r + (255,))
    tw = draw.textlength(text, font=FONT)
    draw.text(((size - tw) / 2, size / 2 - 6), text, fill=(255, 255, 255, 255), font=FONT)
    return image


def draw_card(canvas, x, y, w, h, title, subtitle, logo):
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((x, y, x + w, y + h), radius=10, fill="#ffffff", outline="#d1d5db", width=2)
    if logo:
        canvas.paste(logo, (x + (w - logo.width) // 2, y + 12), logo)
    draw.text((x + 8, y + h - 34), title[:14], fill="#111827", font=FONT)
    draw.text((x + 8, y + h - 18), subtitle[:16], fill="#6b7280", font=FONT)


def draw_arrow(draw, x1, y, x2):
    draw.line((x1, y, x2 - 8, y), fill="#9ca3af", width=2)
    draw.polygon([(x2, y), (x2 - 9, y - 5), (x2 - 9, y + 5)], fill="#9ca3af")


def render_row(title: str, steps: list, filename: str) -> Path:
    card_w, card_h, gap, margin = 96, 96, 16, 32
    width = margin * 2 + len(steps) * card_w + max(0, len(steps) - 1) * gap
    height = 260
    canvas = Image.new("RGB", (width, height), "#ffffff")
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 20), title, fill="#111827", font=FONT)
    y = 56
    for index, step in enumerate(steps):
        x = margin + index * (card_w + gap)
        if step["logo"] == "badge":
            logo = make_badge(step["badge"], step["color"])
        else:
            logo = fetch_simple_icon(step["logo"], step["color"])
        draw_card(canvas, x, y, card_w, card_h, step["title"], step["sub"], logo)
        if index < len(steps) - 1:
            draw_arrow(draw, x + card_w + 2, y + card_h // 2, x + card_w + gap)
    path = OUT / filename
    canvas.save(path, "PNG", optimize=True)
    return path


def main():
    lakehouse = [
        {"logo": "badge", "badge": "FAO", "color": "009FDA", "title": "FAO/WB", "sub": "REST"},
        {"logo": "microsoftazure", "color": "0078D4", "title": "ADLS", "sub": "Gen2"},
        {"logo": "microsoftazure", "color": "0078D4", "title": "ADF", "sub": "schedule"},
        {"logo": "databricks", "color": "FF3621", "title": "Databricks", "sub": "Autoload"},
        {"logo": "microsoftazure", "color": "0078D4", "title": "OCR", "sub": "Doc Intel"},
        {"logo": "apachespark", "color": "E25A1C", "title": "Bronze", "sub": "Delta"},
        {"logo": "apachespark", "color": "E25A1C", "title": "Silver", "sub": "Delta"},
        {"logo": "apachespark", "color": "E25A1C", "title": "Gold", "sub": "tables"},
        {"logo": "mlflow", "color": "0194E2", "title": "MLflow", "sub": "Prophet"},
        {"logo": "powerbi", "color": "F2C811", "title": "Power BI", "sub": "semantic"},
        {"logo": "html5", "color": "E34F26", "title": "Web CC", "sub": "/0.1-6"},
        {"logo": "microsoftteams", "color": "6264A7", "title": "Teams", "sub": "alerts"},
    ]
    satellite = [
        {"logo": "badge", "badge": "S1", "color": "003247", "title": "Sentinel-1", "sub": "VV/VH"},
        {"logo": "googlecloud", "color": "4285F4", "title": "Sen1Floods", "sub": "GCS"},
        {"logo": "python", "color": "3776AB", "title": "preprocess", "sub": "GeoTIFF"},
        {"logo": "numpy", "color": "013243", "title": "chip.npz", "sub": "sample"},
        {"logo": "pytorch", "color": "EE4C2C", "title": "train", "sub": "U-Net"},
        {"logo": "nvidia", "color": "76B900", "title": "NVIDIA", "sub": "DLI"},
        {"logo": "pytorch", "color": "EE4C2C", "title": "infer", "sub": "prob map"},
        {"logo": "badge", "badge": "CRF", "color": "0B3D91", "title": "CRF", "sub": "optional"},
        {"logo": "badge", "badge": "{ }", "color": "374151", "title": "JSON", "sub": "flood_sample"},
        {"logo": "html5", "color": "E34F26", "title": "UI", "sub": "/0.7"},
    ]
    p1 = render_row("Pillar A — Lakehouse pipeline", lakehouse, "agroguard-lakehouse-pipeline.png")
    p2 = render_row("Pillar B — Satellite flood pipeline", satellite, "agroguard-satellite-pipeline.png")
    print(p1)
    print(p2)


if __name__ == "__main__":
    main()