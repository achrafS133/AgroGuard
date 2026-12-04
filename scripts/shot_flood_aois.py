"""Capture Flood /0.7 screenshots for each Morocco AOI into docs/screenshots/."""
from __future__ import annotations

import asyncio
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"
CITIES = [
    ("sebou", "Sebou / Gharb (Kénitra)"),
    ("casa", "Casablanca"),
    ("rabat", "Rabat–Salé"),
    ("marrakech", "Marrakech"),
    ("fes", "Fès"),
    ("agadir", "Agadir / Souss"),
    ("tanger", "Tanger"),
    ("oujda", "Oujda"),
    ("meknes", "Meknès"),
]
URL = "http://127.0.0.1:8765/index.html?v=flood-shot-readme#flood"


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1440, "height": 900})
        await page.goto(URL, wait_until="networkidle")
        # Ensure EN
        en = page.locator('button:has-text("EN")').first
        if await en.count():
            await en.click()
        await page.wait_for_selector(".display")

        for city_id, label in CITIES:
            btn = page.locator(f'button[data-flood-city="{city_id}"]').first
            await btn.click()
            await page.wait_for_function(
                """(id) => {
                  const h = document.querySelector('.display')?.textContent || '';
                  const kpi = document.querySelector('.kpi b')?.textContent || '';
                  return h.includes('Flood') && kpi.includes('%') && !h.includes('Reading');
                }""",
                arg=city_id,
                timeout=15000,
            )
            # Settle canvas paint
            await page.wait_for_timeout(800)
            path = OUT / f"flood-aoi-{city_id}.png"
            await page.screenshot(path=str(path), type="png")
            heading = await page.locator(".display").inner_text()
            kpi = await page.locator(".kpi b").first.inner_text()
            print(f"OK {city_id}: {heading} | {kpi} -> {path.name}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
