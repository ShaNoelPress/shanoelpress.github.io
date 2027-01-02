#!/usr/bin/env python3
"""Capture full-page review screenshots after every cover image has loaded."""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_review"
BASE = "http://127.0.0.1:8080"

PAGES = [
    ("home", f"{BASE}/"),
    ("jamie-tickle", f"{BASE}/jamie-tickle/"),
    ("pippa-bramble", f"{BASE}/pippa-bramble/"),
    ("tarin-vale", f"{BASE}/tarin-vale/"),
    ("parker-ashridge", f"{BASE}/parker-ashridge/"),
    ("shannan-ellis", f"{BASE}/shannan-ellis/"),
    ("robert-ulm", f"{BASE}/robert-ulm/"),
    ("word-searches", f"{BASE}/word-searches/"),
    ("coloring-books", f"{BASE}/coloring-books/"),
    ("childrens-books", f"{BASE}/childrens-books/"),
    ("large-print", f"{BASE}/large-print/"),
    ("mindfulness-personal-growth", f"{BASE}/mindfulness-personal-growth/"),
    ("privacy", f"{BASE}/privacy/"),
]
VIEWPORTS = {
    "desktop": {"width": 1280, "height": 900},
    "mobile": {"width": 390, "height": 844},
}

LOAD_IMAGES = """
async () => {
  const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
  document.querySelectorAll("img").forEach((img) => {
    img.loading = "eager";
    img.decoding = "sync";
  });
  const height = Math.max(document.body.scrollHeight, document.documentElement.scrollHeight);
  for (let y = 0; y < height; y += 280) {
    window.scrollTo(0, y);
    await delay(120);
  }
  window.scrollTo(0, document.body.scrollHeight);
  await delay(200);
  await Promise.all(
    [...document.images].map((img) => {
      if (img.complete && img.naturalWidth > 0) return Promise.resolve();
      return new Promise((resolve) => {
        img.addEventListener("load", resolve, { once: true });
        img.addEventListener("error", resolve, { once: true });
      });
    })
  );
  await Promise.all(
    [...document.images].map((img) => (img.decode ? img.decode().catch(() => {}) : Promise.resolve()))
  );
  window.scrollTo(0, 0);
  await delay(300);
  return [...document.images]
    .filter((img) => !img.naturalWidth)
    .map((img) => img.getAttribute("src"));
}
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    png_dir = Path("/tmp/review-png")
    png_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        for vp_name, viewport in VIEWPORTS.items():
            context = browser.new_context(viewport=viewport, device_scale_factor=1)
            page = context.new_page()
            for name, url in PAGES:
                page.goto(url, wait_until="networkidle", timeout=60000)
                if name == "home" and vp_name == "desktop":
                    page.locator(".genre-menu summary").click()
                    page.wait_for_timeout(200)
                missing = page.evaluate(LOAD_IMAGES)
                if missing:
                    raise SystemExit(f"{name} {vp_name} missing images: {missing}")
                png = png_dir / f"{name}-{vp_name}.png"
                page.screenshot(path=str(png), full_page=True)
                image = Image.open(png).convert("RGB")
                jpg = OUT / f"{name}-{vp_name}.jpg"
                image.save(jpg, "JPEG", quality=78, optimize=True, progressive=True)
                print(f"{jpg.relative_to(ROOT)} {image.size[0]}x{image.size[1]} {jpg.stat().st_size}")
            context.close()
        browser.close()


if __name__ == "__main__":
    main()
