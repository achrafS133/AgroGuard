"""Render professional architecture PNGs (layered pipelines + orchestration DAG)."""

from __future__ import annotations

import io
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "architecture"
FONT_PATH = Path(r"C:\Windows\Fonts\segoeui.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\segoeuib.ttf")


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = FONT_BOLD if bold and FONT_BOLD.exists() else FONT_PATH
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def fetch_icon(slug: str, color: str, size: int = 32) -> Image.Image:
    url = f"https://cdn.simpleicons.org/{slug}/{color.lstrip('#')}"
    req = urllib.request.Request(url, headers={"User-Agent": "AgroGuard-arch/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            img = Image.open(io.BytesIO(resp.read())).convert("RGBA")
            return img.resize((size, size), Image.Resampling.LANCZOS)
    except Exception:
        tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        d.rounded_rectangle((0, 0, size, size), radius=6, fill=f"#{color.lstrip('#')}")
        d.text((4, size // 2 - 6), slug[:2].upper(), fill="#fff", font=_font(10, True))
        return tile


def badge(text: str, bg: str, size: int = 32) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, size, size), radius=6, fill=f"#{bg.lstrip('#')}")
    d.text((size // 2 - len(text) * 3, size // 2 - 7), text, fill="#fff", font=_font(9, True))
    return img


def paste_icon(canvas: Image.Image, icon: Image.Image, x: int, y: int):
    canvas.paste(icon, (x, y), icon)


def draw_layer(
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    title: str,
    items: list[tuple[str, str, str]],
):
    """items: (slug|badge, color_or_text, label)"""
    draw.rounded_rectangle((x, y, x + w, y + h), radius=8, fill="#ffffff", outline="#d1d5db", width=2)
    draw.text((x + 12, y + 10), title, fill="#111827", font=_font(13, True))
    iy = y + 38
    for entry in items:
        if entry[0] == "badge":
            ic = badge(entry[1], entry[2])
        else:
            ic = fetch_icon(entry[0], entry[2])
        paste_icon(canvas, ic, x + 14, iy)
        label = entry[3] if entry[0] == "badge" else entry[1]
        draw.text((x + 54, iy + 8), label, fill="#374151", font=_font(11))
        iy += 40
        if iy > y + h - 30:
            break


def lakehouse_architecture():
    w, h = 1100, 520
    img = Image.new("RGB", (w, h), "#f9fafb")
    d = ImageDraw.Draw(img)
    d.text((40, 24), "AgroGuard — Pillar A: Food security lakehouse", fill="#111827", font=_font(18, True))
    d.text((40, 52), "Sources → ingest → medallion → analytics → consumption (maps to workflow_config.json)", fill="#6b7280", font=_font(11))

    col_w, row_y, gap = 200, 90, 12
    cols = [
        (
            "Sources",
            [
                ("badge", "FAO", "009FDA", "FAO FPMA API"),
                ("badge", "WB", "002244", "World Bank API"),
                ("microsoftazure", "ADLS", "0078D4"),
            ],
        ),
        (
            "Ingest",
            [
                ("microsoftazure", "ADF", "0078D4"),
                ("databricks", "Autoloader", "FF3621"),
                ("microsoftazure", "Doc Intel OCR", "0078D4"),
            ],
        ),
        (
            "Medallion",
            [
                ("apachespark", "Bronze Delta", "E25A1C"),
                ("apachespark", "Silver Delta", "E25A1C"),
                ("apachespark", "Gold tables", "E25A1C"),
                ("databricks", "Unity Catalog", "FF3621"),
            ],
        ),
        (
            "Analytics",
            [
                ("python", "Z-score alerts", "3776AB"),
                ("mlflow", "Prophet + MLflow", "0194E2"),
            ],
        ),
        (
            "Consumption",
            [
                ("powerbi", "Power BI", "F2C811"),
                ("html5", "Command center", "E34F26"),
                ("microsoftteams", "Teams / Logic Apps", "6264A7"),
                ("githubactions", "GitHub Actions CI", "2088FF"),
            ],
        ),
    ]
    x = 40
    for title, items in cols:
        height = 48 + len(items) * 40
        draw_layer(img, d, x, row_y, col_w, height, title, [(i[0], i[1], i[2]) if i[0] != "badge" else ("badge", i[1], i[2], i[3]) for i in items])
        cx = x + col_w // 2
        if x > 40:
            d.line((x - gap, row_y + 60, x, row_y + 60), fill="#9ca3af", width=2)
            d.polygon([(x, row_y + 60), (x - 8, row_y + 55), (x - 8, row_y + 65)], fill="#9ca3af")
        x += col_w + gap

    d.rounded_rectangle((40, 400, w - 40, 490), radius=10, fill="#ffffff", outline="#e5e7eb")
    d.text((56, 418), "Gold artifacts", fill="#2b5945", font=_font(12, True))
    d.text(
        (56, 442),
        "food_security_summary · commodity_indices · food_stress_alerts · price_forecasts · agroguard.bi.*",
        fill="#374151",
        font=_font(10),
    )
    d.text(
        (56, 468),
        "Wheel on dbfs:/libs/ · detect_anomalies · train_forecasts · ingest_global_indices",
        fill="#6b7280",
        font=_font(9),
    )

    path = OUT / "agroguard-lakehouse-architecture.png"
    img.save(path, optimize=True)
    return path


def satellite_architecture():
    w, h = 1000, 480
    img = Image.new("RGB", (w, h), "#f9fafb")
    d = ImageDraw.Draw(img)
    d.text((40, 24), "AgroGuard — Pillar B: Sentinel-1 flood module (optional)", fill="#111827", font=_font(18, True))
    d.text((40, 52), "Isolated from Databricks job · pip install -e \".[satellite]\"", fill="#6b7280", font=_font(11))

    phases = [
        ("Data", [("badge", "S1", "003247", "Sentinel-1 VV/VH"), ("googlecloud", "Sen1Floods11 GCS", "4285F4")]),
        ("Prepare", [("python", "preprocess.py", "3776AB"), ("numpy", "chip.npz sample", "013243"), ("python", "augment / dataset", "3776AB")]),
        ("Model", [("pytorch", "U-Net ResNet34", "EE4C2C"), ("nvidia", "DLI BCE+Dice", "76B900")]),
        ("Infer & post", [("pytorch", "infer.py", "EE4C2C"), ("badge", "CRF", "0B3D91", "postprocess ETCI")]),
        ("Serve", [("badge", "JSON", "374151", "flood_sample.json"), ("html5", "UI /0.7 + vitrine", "E34F26")]),
    ]
    col_w, x, y, gap = 180, 40, 90, 14
    for title, items in phases:
        hcol = 48 + len(items) * 42
        draw_layer(img, d, x, y, col_w, hcol, title, [(i[0], i[1], i[2]) if i[0] != "badge" else ("badge", i[1], i[2], i[3]) for i in items])
        if x > 40:
            d.line((x - gap, y + 70, x, y + 70), fill="#9ca3af", width=2)
            d.polygon([(x, y + 70), (x - 8, y + 65), (x - 8, y + 75)], fill="#9ca3af")
        x += col_w + gap

    path = OUT / "agroguard-satellite-architecture.png"
    img.save(path, optimize=True)
    return path


def orchestration_dag():
    w, h = 720, 620
    img = Image.new("RGB", (w, h), "#ffffff")
    d = ImageDraw.Draw(img)
    d.text((36, 20), "Daily orchestration — Databricks Job", fill="#111827", font=_font(17, True))
    paste_icon(img, fetch_icon("microsoftazure", "0078D4", 28), 36, 46)
    d.text((70, 50), "Triggered by Azure Data Factory (daily)", fill="#6b7280", font=_font(10))

    tasks = [
        ("Setup_Governance", "0078D4"),
        ("Ingest_Global_Indices", "FF3621"),
        ("Ingest_And_OCR", "FF3621"),
        ("Transform_Silver_Gold", "E25A1C"),
        ("Anomaly_Detection", "0194E2"),
        ("Model_Training", "0194E2"),
        ("Send_Alerts", "6264A7"),
        ("Table_Maintenance", "E25A1C"),
    ]
    box_w, box_h, cx = 260, 40, w // 2

    def box(name: str, color: str, y: int, x_center: int = cx):
        x1 = x_center - box_w // 2
        d.rounded_rectangle((x1, y, x1 + box_w, y + box_h), radius=8, fill="#f9fafb", outline=f"#{color}", width=2)
        d.text((x1 + 12, y + 12), name, fill="#111827", font=_font(10, True))
        return x_center, y + box_h

    y0 = 90
    _, b0 = box("Setup_Governance", "0078D4", y0)
    _, b1a = box("Ingest_Global_Indices", "FF3621", b0 + 24, cx - 150)
    _, b1b = box("Ingest_And_OCR", "FF3621", b0 + 24, cx + 150)
    merge_y = max(b1a, b1b) + 24
    _, b2 = box("Transform_Silver_Gold", "E25A1C", merge_y)
    _, b3a = box("Anomaly_Detection", "0194E2", b2 + 24, cx - 150)
    _, b3b = box("Model_Training", "0194E2", b2 + 24, cx + 150)
    end_y = max(b3a, b3b) + 24
    _, b4a = box("Send_Alerts", "6264A7", end_y, cx - 150)
    _, b4b = box("Table_Maintenance", "E25A1C", end_y, cx + 150)

    def varr(x, y1, y2):
        d.line((x, y1, x, y2 - 6), fill="#9ca3af", width=2)
        d.polygon([(x, y2), (x - 5, y2 - 8), (x + 5, y2 - 8)], fill="#9ca3af")

    varr(cx, y0 + box_h, b0 + 24)
    varr(cx - 150, b0 + 24 + box_h, merge_y)
    varr(cx + 150, b0 + 24 + box_h, merge_y)
    d.line((cx - 150, b0 + 24 + box_h // 2, cx + 150, b0 + 24 + box_h // 2), fill="#9ca3af", width=2)
    varr(cx, merge_y + box_h, b2 + 24)
    varr(cx - 150, b2 + 24 + box_h, end_y)
    varr(cx + 150, b2 + 24 + box_h, end_y)
    d.line((cx - 150, b2 + 24 + box_h // 2, cx + 150, b2 + 24 + box_h // 2), fill="#9ca3af", width=2)
    varr(cx - 150, end_y + box_h, end_y + box_h + 24)
    varr(cx + 150, end_y + box_h, end_y + box_h + 24)

    path = OUT / "agroguard-orchestration-pipeline.png"
    img.save(path, optimize=True)
    return path


def system_context():
    w, h = 900, 380
    img = Image.new("RGB", (w, h), "#ffffff")
    d = ImageDraw.Draw(img)
    d.text((w // 2 - 200, 20), "AgroGuard — system context", fill="#111827", font=_font(18, True))

    for idx, (title, sub, icons) in enumerate(
        [
            ("Pillar A — Lakehouse", "Azure · Morocco food prices", [("databricks", "FF3621"), ("microsoftazure", "0078D4"), ("powerbi", "F2C811")]),
            ("Pillar B — Satellite", "SAR flood sample", [("nvidia", "76B900"), ("pytorch", "EE4C2C"), ("googlecloud", "4285F4")]),
        ]
    ):
        x = 40 + idx * 430
        d.rounded_rectangle((x, 70, x + 400, 320), radius=12, fill="#f9fafb", outline="#e5e7eb", width=2)
        d.text((x + 20, 90), title, fill="#111827", font=_font(14, True))
        d.text((x + 20, 115), sub, fill="#6b7280", font=_font(10))
        ix = x + 20
        for slug, col in icons:
            paste_icon(img, fetch_icon(slug, col, 36), ix, 150)
            ix += 48
        if idx == 0:
            d.text((x + 20, 210), "ADF → Databricks Job → Delta Gold → Power BI / web", fill="#374151", font=_font(10))
        else:
            d.text((x + 20, 210), "chip.npz → infer → flood_sample.json → /0.7", fill="#374151", font=_font(10))

    d.line((440, 195, 460, 195), fill="#cbd5e1", width=2)
    d.text((448, 180), "future", fill="#9ca3af", font=_font(8))

    path = OUT / "agroguard-system-context.png"
    img.save(path, optimize=True)
    return path


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    paths = [
        system_context(),
        lakehouse_architecture(),
        satellite_architecture(),
        orchestration_dag(),
    ]
    for p in paths:
        print(p)
    # Legacy filenames used in old README — mirror lakehouse row for backwards links
    legacy = OUT / "agroguard-lakehouse-pipeline.png"
    import shutil

    shutil.copy(OUT / "agroguard-lakehouse-architecture.png", legacy)
    shutil.copy(OUT / "agroguard-satellite-architecture.png", OUT / "agroguard-satellite-pipeline.png")


if __name__ == "__main__":
    main()