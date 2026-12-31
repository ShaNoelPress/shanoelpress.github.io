#!/usr/bin/env python3
"""Build the ShaNoelPress static site from data/catalog.json and data/links.json."""

from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
COVER_SRC_CANDIDATES = [
    Path("/tmp/site_assets/covers"),
    ROOT / "source-covers",
]
COVER_OUT = ROOT / "assets" / "covers"
OG_OUT = ROOT / "assets" / "og"

SITE_URL = "https://shanoelpress.com"
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
COPYRIGHT = "© 2026 KB Moviebox LLC, ShaNoelPress."

FONTS = {
    "home": "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Nunito+Sans:wght@400;700&display=swap",
    "jamie-tickle": "https://fonts.googleapis.com/css2?family=Fredoka:wght@500;700&family=Nunito:wght@400;700;800&display=swap",
    "pippa-bramble": "https://fonts.googleapis.com/css2?family=Nunito:wght@400;700;800&display=swap",
    "tarin-vale": "https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;700&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&display=swap",
    "parker-ashridge": "https://fonts.googleapis.com/css2?family=Oswald:wght@500;600&family=Source+Sans+3:wght@400;700&display=swap",
    "privacy": "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Nunito+Sans:wght@400;700&display=swap",
}

THEME = {
    "home": "",
    "jamie-tickle": "theme-jamie",
    "pippa-bramble": "theme-pippa",
    "tarin-vale": "theme-tarin",
    "parker-ashridge": "theme-parker",
    "privacy": "theme-privacy",
}

SOCIAL_SVG = {
    "tiktok": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 3c.4 2.6 1.9 4.4 4.5 4.7v3.1c-1.5 0-2.9-.5-4.1-1.3v6.7c0 3.5-2.8 6.3-6.3 6.3S2.3 19.7 2.3 16.2 5.1 9.9 8.6 9.9c.4 0 .8 0 1.2.1v3.2c-.4-.1-.8-.2-1.2-.2-1.7 0-3.1 1.4-3.1 3.1s1.4 3.1 3.1 3.1 3.1-1.4 3.1-3.1V3h2.8z"/></svg>',
    "instagram": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h10a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4zm0 2a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2H7zm5 3.2A3.8 3.8 0 1 1 8.2 12 3.8 3.8 0 0 1 12 8.2zm0 2A1.8 1.8 0 1 0 13.8 12 1.8 1.8 0 0 0 12 10.2zM17.4 6.6a1 1 0 1 1-1 1 1 1 0 0 1 1-1z"/></svg>',
    "pinterest": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-3.6 19.3c-.1-.8-.2-2 0-2.9l1.2-5s-.3-.6-.3-1.5c0-1.4.8-2.5 1.9-2.5.9 0 1.3.7 1.3 1.5 0 .9-.6 2.3-.9 3.5-.3 1.1.5 1.9 1.6 1.9 1.9 0 3.2-2.4 3.2-5.3 0-2.2-1.5-3.8-4.2-3.8-3.1 0-5 2.3-5 4.8 0 .9.3 1.5.7 2 .2.2.2.3.1.6l-.2.9c-.1.3-.3.4-.6.3-1.6-.7-2.4-2.5-2.4-4.6 0-3.4 2.9-7.5 8.5-7.5 4.5 0 7.5 3.3 7.5 6.8 0 4.7-2.6 8.2-6.5 8.2-1.3 0-2.5-.7-2.9-1.5l-.8 3c-.3 1.1-1 2.4-1.5 3.2A10 10 0 1 0 12 2z"/></svg>',
}

SOCIAL_LABEL = {
    "tiktok": "TikTok",
    "instagram": "Instagram",
    "pinterest": "Pinterest",
}

BRAND_COVER = {
    "jamie-tickle": "B0FHWW48QP",
    "pippa-bramble": "B0HNPXQ8PN",
    "tarin-vale": "B0GHN4RN4P",
    "parker-ashridge": "B0HTS8QHNM",
}

OG_COLORS = {
    "home": ((44, 36, 28), (246, 241, 232), (139, 58, 42)),
    "jamie-tickle": ((255, 107, 53), (255, 244, 214), (42, 24, 64)),
    "pippa-bramble": ((31, 95, 90), (238, 247, 244), (27, 58, 58)),
    "tarin-vale": ((28, 36, 48), (243, 240, 234), (44, 74, 110)),
    "parker-ashridge": ((42, 51, 36), (236, 231, 220), (61, 79, 47)),
    "privacy": ((44, 36, 28), (246, 241, 232), (139, 58, 42)),
}


def e(text: str | None) -> str:
    return html.escape(text or "", quote=True)


def load_json(path: Path):
    return json.loads(path.read_text())


def find_cover_src() -> Path:
    for candidate in COVER_SRC_CANDIDATES:
        if candidate.exists():
            return candidate
    raise SystemExit("Cover source folder not found")


def optimize_covers(asins: list[str]) -> None:
    COVER_OUT.mkdir(parents=True, exist_ok=True)
    src_dir = None
    for candidate in COVER_SRC_CANDIDATES:
        if candidate.exists():
            src_dir = candidate
            break
    for asin in asins:
        dest = COVER_OUT / f"{asin}.jpg"
        src = (src_dir / f"{asin}.jpg") if src_dir else None
        if src and src.exists():
            im = Image.open(src).convert("RGB")
            im.thumbnail((480, 720), Image.Resampling.LANCZOS)
            im.save(dest, "JPEG", quality=78, optimize=True, progressive=True)
        elif not dest.exists():
            raise SystemExit(f"Missing cover for {asin}")


def make_favicon() -> None:
    icon_dir = ROOT / "assets" / "icons"
    icon_dir.mkdir(parents=True, exist_ok=True)
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="12" fill="#2c241c"/>
  <text x="32" y="42" text-anchor="middle" font-family="Georgia, serif" font-size="26" fill="#f6f1e8">SP</text>
</svg>
"""
    (ROOT / "favicon.svg").write_text(svg)
    img = Image.new("RGB", (64, 64), (44, 36, 28))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((0, 0, 63, 63), radius=12, fill=(44, 36, 28))
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    draw.text((32, 34), "SP", fill=(246, 241, 232), font=font, anchor="mm")
    img.save(ROOT / "favicon.ico", sizes=[(32, 32), (64, 64)])
    img.resize((180, 180), Image.Resampling.LANCZOS).save(icon_dir / "apple-touch-icon.png")


def make_og(slug: str, title: str, subtitle: str, cover_asin: str | None) -> None:
    OG_OUT.mkdir(parents=True, exist_ok=True)
    bg, panel, ink = OG_COLORS[slug]
    canvas = Image.new("RGB", (1200, 630), bg)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((40, 40, 1160, 590), fill=panel)
    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 54)
        sub_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
    except OSError:
        title_font = ImageFont.load_default()
        sub_font = title_font
    text_x = 80
    if cover_asin:
        cover_path = COVER_OUT / f"{cover_asin}.jpg"
        if cover_path.exists():
            cover = Image.open(cover_path).convert("RGB")
            cover.thumbnail((280, 420), Image.Resampling.LANCZOS)
            canvas.paste(cover, (820, 105))
            text_x = 80
    draw.text((text_x, 180), title, fill=ink, font=title_font)
    draw.text((text_x, 270), subtitle, fill=ink, font=sub_font)
    canvas.save(OG_OUT / f"{slug}.jpg", "JPEG", quality=82, optimize=True)


def prefix_for(depth: int) -> str:
    return "" if depth == 0 else "../" * depth


def social_list(social: dict) -> str:
    if not social:
        return ""
    items = []
    for net in ("tiktok", "instagram", "pinterest"):
        info = social.get(net)
        if not info:
            continue
        items.append(
            f'<li><a href="{e(info["url"])}" rel="noopener noreferrer" '
            f'aria-label="{e(SOCIAL_LABEL[net])} {e(info["handle"])}">{SOCIAL_SVG[net]}</a></li>'
        )
    return f'<ul class="social">{"".join(items)}</ul>' if items else ""


def kit_block(brand: dict, where: str) -> str:
    kit = brand["kit"]
    note = ""
    if brand["audience"] == "kids":
        note = (
            f'<p class="signup-note">Parents and grown-ups can sign up for {e(brand["name"])} news. '
            "Please do not enter a child’s email address.</p>"
        )
    else:
        note = f'<p class="signup-note">Sign up to hear about new books from {e(brand["name"])}.</p>'
    heading = "Stay in touch" if where == "top" else "Get new book notes"
    return f"""
    <section class="section" id="signup-{e(where)}" aria-labelledby="signup-{e(where)}-title">
      <div class="signup-panel">
        <h2 id="signup-{e(where)}-title">{heading}</h2>
        {note}
        <div class="kit-slot">
          <script async data-uid="{e(kit["uid"])}" src="{e(kit["script"])}"></script>
        </div>
      </div>
    </section>
    """


def footer(depth: int) -> str:
    p = prefix_for(depth)
    return f"""
    <footer class="site-footer">
      <div class="wrap">
        <p>{e(DISCLOSURE)}</p>
        <p>{e(COPYRIGHT)}</p>
        <p><a href="{p}privacy/">Privacy</a> · <a href="mailto:hello@shanoelpress.com">hello@shanoelpress.com</a></p>
      </div>
    </footer>
    """


def layout(*, depth: int, page_key: str, title: str, description: str, canonical: str, og_image: str, body: str, extra_head: str = "") -> str:
    p = prefix_for(depth)
    theme = THEME[page_key]
    font = FONTS[page_key]
    body_class = f' class="{theme}"' if theme else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{e(canonical)}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{e(canonical)}">
  <meta property="og:image" content="{e(og_image)}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="{p}favicon.svg" type="image/svg+xml">
  <link rel="icon" href="{p}favicon.ico" sizes="any">
  <link rel="apple-touch-icon" href="{p}assets/icons/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{font}" rel="stylesheet">
  <link rel="stylesheet" href="{p}css/styles.css">
  {extra_head}
</head>
<body{body_class}>
  <a class="skip-link" href="#main">Skip to content</a>
  {body}
  {footer(depth)}
  <script src="{p}js/site.js" defer></script>
</body>
</html>
"""


def buy_button(asin: str, links: dict) -> str:
    entry = links.get(asin) or {}
    url = entry.get("url")
    if not url:
        return ""
    return (
        f'<a class="btn" data-link-key="{e(asin)}" href="{e(url)}" rel="noopener noreferrer sponsored">'
        f'{e(entry.get("label") or "Buy on Amazon")}</a>'
    )


def book_card(book: dict, links: dict, depth: int, featured: bool = False) -> str:
    p = prefix_for(depth)
    subtitle = f'<p class="subtitle">{e(book["display_subtitle"])}</p>' if book.get("display_subtitle") else ""
    formats = ", ".join(book.get("formats") or [])
    size_line = ""
    if book["brand_slug"] == "parker-ashridge" and "Field Edition" in book["display_title"]:
        size_line = '<p class="formats">Pocket-sized 4 x 6 inch</p>'
    card_class = "book-card featured-book" if featured else "book-card"
    return f"""
      <article class="{card_class}" data-asin="{e(book["asin"])}">
        <img src="{p}{e(book["cover"])}" alt="Cover of {e(book["display_title"])}" width="480" height="720" loading="lazy" decoding="async">
        <div>
          <h3>{e(book["display_title"])}</h3>
          {subtitle}
          <p class="formats">{e(formats)}</p>
          {size_line}
          <p>{e(book["description"])}</p>
          {buy_button(book["asin"], links)}
        </div>
      </article>
    """


def set_card(item: dict, books_by_id: dict, links: dict, depth: int) -> str:
    p = prefix_for(depth)
    covers = "".join(
        f'<img src="{p}{e(src)}" alt="Cover of {e(books_by_id[bid]["display_title"])}" width="480" height="720" loading="lazy" decoding="async">'
        for src, bid in zip(item["covers"], item["book_ids"])
    )
    titles = " + ".join(books_by_id[bid]["display_title"] for bid in item["book_ids"])
    entry = links.get(item["sku"]) or {}
    url = entry.get("url")
    if url:
        action = (
            f'<a class="btn" data-link-key="{e(item["sku"])}" href="{e(url)}" rel="noopener noreferrer">'
            f'{e(entry.get("label") or "Buy on TikTok Shop")}</a>'
        )
    else:
        action = '<p class="status-label">Coming to TikTok Shop</p>'
    return f"""
      <article class="set-card" data-sku="{e(item["sku"])}">
        <div class="set-covers">{covers}</div>
        <h3>{e(item["display_name"])}</h3>
        <p class="subtitle">{e(item["name"])}</p>
        <p>{e(titles)}</p>
        {action}
      </article>
    """


SERIES_HEADINGS = {
    "First Responders Word Search: Break Room Edition": "Break Room Word Search",
}


def series_heading(series: str | None) -> str:
    if not series:
        return "Coming Soon"
    return SERIES_HEADINGS.get(series, series)


def series_anchor(label: str) -> str:
    slug = "".join(ch.lower() if ch.isalnum() else "-" for ch in label)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-") or "series"


def count_label(n: int) -> str:
    return "1 book" if n == 1 else f"{n} books"


def group_by_series(items: list[dict], series_key: str = "series") -> list[tuple[str | None, list[dict]]]:
    groups: dict[str | None, list[dict]] = {}
    order: list[str | None] = []
    for item in items:
        series = item.get(series_key) or None
        if series not in groups:
            groups[series] = []
            order.append(series)
        groups[series].append(item)
    ranked = sorted(order, key=lambda key: (-len(groups[key]), order.index(key)))
    return [(key, groups[key]) for key in ranked]


def series_group_html(heading: str, cards_html: str, count: int, grid_class: str) -> str:
    anchor = series_anchor(heading)
    return f"""
        <section class="series-group" aria-labelledby="series-{e(anchor)}">
          <div class="series-heading">
            <h3 id="series-{e(anchor)}">{e(heading)}</h3>
            <p class="series-count">{e(count_label(count))}</p>
          </div>
          <div class="{grid_class}">
            {cards_html}
          </div>
        </section>
    """


def soon_card(item: dict) -> str:
    subtitle = f'<p class="subtitle">{e(item["subtitle"])}</p>' if item.get("subtitle") else ""
    desc = f'<p>{e(item["description"])}</p>' if item.get("description") else ""
    return f"""
      <article class="soon-card">
        <div class="soon-placeholder" role="img" aria-label="Coming soon: {e(item["title"])}">
          <span class="soon-placeholder-kicker">Coming soon</span>
          <span class="soon-placeholder-title">{e(item["title"])}</span>
        </div>
        <p class="meta">{e(item["launch_label"])}</p>
        <h3>{e(item["title"])}</h3>
        {subtitle}
        {desc}
      </article>
    """


def header_home() -> str:
    return """
    <header class="site-header">
      <div class="wrap header-row">
        <a class="brand-lockup" href="./">
          <strong>ShaNoelPress</strong>
          <span>Independent publisher</span>
        </a>
      </div>
    </header>
    """


def header_brand(brand: dict) -> str:
    return f"""
    <header class="site-header">
      <div class="wrap header-row">
        <div class="brand-lockup">
          <strong>{e(brand["name"])}</strong>
          <span>A ShaNoelPress author</span>
        </div>
        <a class="back-home" href="../">ShaNoelPress home</a>
      </div>
    </header>
    """


def header_privacy() -> str:
    return """
    <header class="site-header">
      <div class="wrap header-row">
        <a class="brand-lockup" href="../">
          <strong>ShaNoelPress</strong>
          <span>Privacy</span>
        </a>
        <a class="back-home" href="../">Home</a>
      </div>
    </header>
    """


def build_home(catalog: dict) -> str:
    cards = []
    for brand in catalog["brands"]:
        asin = BRAND_COVER[brand["slug"]]
        book = next(b for b in catalog["live_books"] if b["asin"] == asin)
        cards.append(
            f"""
            <a class="card brand-card" href="{e(brand["slug"])}/">
              <img src="{e(book["cover"])}" alt="Cover of {e(book["display_title"])}" width="480" height="720" loading="lazy" decoding="async">
              <div>
                <h3>{e(brand["name"])}</h3>
                <p>{e(brand["blurb"])}</p>
              </div>
            </a>
            """
        )
    butters = catalog["butters"]
    body = f"""
    {header_home()}
    <main id="main">
      <section class="hero">
        <div class="wrap">
          <h1>Books for young readers and grown-ups</h1>
          <p class="lede">{e(catalog["publisher"]["blurb"])}</p>
          <p class="contact-line">Contact: <a href="mailto:{e(catalog["publisher"]["contact_email"])}">{e(catalog["publisher"]["contact_email"])}</a></p>
        </div>
      </section>
      <section class="section" aria-labelledby="authors-title">
        <div class="wrap">
          <h2 id="authors-title">Authors</h2>
          <div class="brand-grid">
            {''.join(cards)}
          </div>
        </div>
      </section>
      <section class="butter-link">
        <div class="wrap">
          <p><a href="{e(butters["url"])}">{e(butters["title"])}</a> by {e(butters["author"])}</p>
        </div>
      </section>
    </main>
    """
    return layout(
        depth=0,
        page_key="home",
        title="ShaNoelPress | Independent publisher",
        description="ShaNoelPress publishes books by Jamie Tickle, Pippa Bramble, Tarin Vale, and Parker Ashridge.",
        canonical=f"{SITE_URL}/",
        og_image=f"{SITE_URL}/assets/og/home.jpg",
        body=body,
    )


def build_brand(catalog: dict, links: dict, brand: dict) -> str:
    books = [b for b in catalog["live_books"] if b["brand_slug"] == brand["slug"]]
    books_by_id = {b["id"]: b for b in catalog["live_books"]}
    sets = [s for s in catalog["sets"] if brand["slug"] in s["show_on"]]
    soon = [s for s in catalog["coming_soon"] if s["brand_slug"] == brand["slug"]]
    featured = brand["slug"] == "tarin-vale"
    grid_class = "book-grid book-grid-featured" if featured else "book-grid"
    live_groups = group_by_series(books)
    soon_by_series: dict[str | None, list[dict]] = {}
    for item in soon:
        soon_by_series.setdefault(item.get("series") or None, []).append(item)

    books_html_parts = []
    used_soon_series: set[str | None] = set()
    has_named_series = any(series for series, _ in live_groups)
    if not has_named_series:
        books_html_parts.append(
            f'<div class="{grid_class}">'
            + "".join(book_card(b, links, 1, featured=featured) for b in books)
            + "</div>"
        )
    else:
        for series, group_books in live_groups:
            cards = "".join(book_card(b, links, 1, featured=featured) for b in group_books)
            extra = soon_by_series.get(series) or []
            if extra:
                cards += "".join(soon_card(item) for item in extra)
                used_soon_series.add(series)
            heading = series_heading(series) if series else "Books"
            books_html_parts.append(
                series_group_html(heading, cards, len(group_books) + len(extra), grid_class)
            )

    remaining_soon = []
    unknown_soon = []
    for series, items in soon_by_series.items():
        if series in used_soon_series:
            continue
        if series:
            remaining_soon.append((series, items))
        else:
            unknown_soon.extend(items)
    remaining_soon.sort(key=lambda pair: (-len(pair[1]), pair[0]))
    soon_groups_html = []
    for series, items in remaining_soon:
        soon_groups_html.append(
            series_group_html(
                series_heading(series),
                "".join(soon_card(item) for item in items),
                len(items),
                "soon-grid",
            )
        )
    if unknown_soon:
        soon_groups_html.append(
            series_group_html(
                "Coming Soon",
                "".join(soon_card(item) for item in unknown_soon),
                len(unknown_soon),
                "soon-grid",
            )
        )
    book_html = "".join(books_html_parts)
    sets_html = ""
    if sets:
        sets_html = f"""
        <section class="section" aria-labelledby="sets-title">
          <div class="wrap">
            <h2 id="sets-title">2-book sets</h2>
            <div class="set-grid">
              {''.join(set_card(s, books_by_id, links, 1) for s in sets)}
            </div>
          </div>
        </section>
        """
    soon_html = ""
    if soon_groups_html:
        soon_html = f"""
        <section class="section" aria-labelledby="soon-title">
          <div class="wrap">
            <h2 id="soon-title">Coming soon</h2>
            {''.join(soon_groups_html)}
          </div>
        </section>
        """
    descriptions = {
        "jamie-tickle": "Playful This or That books by Jamie Tickle for kids and families.",
        "pippa-bramble": "Colorful word search books by Pippa Bramble for kids ages 5 to 7.",
        "tarin-vale": "The Anywhere Worker and productivity writing by Tarin Vale.",
        "parker-ashridge": "Word search gifts by Parker Ashridge for service members, veterans, and professionals.",
    }
    body = f"""
    {header_brand(brand)}
    <main id="main">
      <section class="hero">
        <div class="wrap">
          <h1>{e(brand["name"])}</h1>
          <p class="lede">{e(brand["blurb"])}</p>
          {social_list(brand.get("social") or {})}
          <p class="contact-line">Contact: <a href="mailto:{e(brand["email"])}">{e(brand["email"])}</a></p>
        </div>
      </section>
      <div class="wrap">
        {kit_block(brand, "top")}
      </div>
      <section class="section" aria-labelledby="books-title">
        <div class="wrap">
          <h2 id="books-title">Books</h2>
          {book_html}
        </div>
      </section>
      {sets_html}
      {soon_html}
      <div class="wrap">
        {kit_block(brand, "bottom")}
      </div>
    </main>
    """
    return layout(
        depth=1,
        page_key=brand["slug"],
        title=f"{brand['name']} | ShaNoelPress",
        description=descriptions[brand["slug"]],
        canonical=f"{SITE_URL}/{brand['slug']}/",
        og_image=f"{SITE_URL}/assets/og/{brand['slug']}.jpg",
        body=body,
    )


def build_privacy() -> str:
    body = """
    <header class="site-header">
      <div class="wrap header-row">
        <a class="brand-lockup" href="../">
          <strong>ShaNoelPress</strong>
          <span>Privacy</span>
        </a>
        <a class="back-home" href="../">Home</a>
      </div>
    </header>
    <main id="main" class="privacy-body wrap">
      <section class="hero">
        <h1>Privacy</h1>
        <p class="lede">This page explains how ShaNoelPress handles email sign-ups and affiliate links.</p>
      </section>
      <h2>Email sign-up</h2>
      <p>Each author page has its own Kit sign-up form. Jamie Tickle, Pippa Bramble, Tarin Vale, and Parker Ashridge each have a separate list, so readers who want news from more than one author sign up on each page.</p>
      <p>Kit uses double opt-in. After you submit a form, check your email and confirm the subscription. You can unsubscribe at any time using the link in any message.</p>
      <p>The Jamie Tickle and Pippa Bramble forms are for parents and grown-ups. We do not collect email addresses from children under 13.</p>
      <h2>Affiliate links</h2>
      <p>Buy buttons for individual books go to Amazon. As an Amazon Associate I earn from qualifying purchases. If a 2-book set later has a TikTok Shop link, that button will go to TikTok Shop.</p>
      <h2>Contact</h2>
      <p>Questions about privacy can be sent to <a href="mailto:hello@shanoelpress.com">hello@shanoelpress.com</a>.</p>
    </main>
    """
    # header already included in body; layout also doesn't add header. Fine.
    return layout(
        depth=1,
        page_key="privacy",
        title="Privacy | ShaNoelPress",
        description="How ShaNoelPress handles Kit email sign-ups, double opt-in, and Amazon affiliate links.",
        canonical=f"{SITE_URL}/privacy/",
        og_image=f"{SITE_URL}/assets/og/privacy.jpg",
        body=body,
    )


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def build_seo() -> None:
    pages = [
        "",
        "jamie-tickle/",
        "pippa-bramble/",
        "tarin-vale/",
        "parker-ashridge/",
        "privacy/",
    ]
    urls = "\n".join(
        f"  <url><loc>{SITE_URL}/{page}</loc></url>" for page in pages
    )
    write(
        ROOT / "sitemap.xml",
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n"
        "</urlset>\n",
    )
    write(
        ROOT / "robots.txt",
        "User-agent: *\nAllow: /\nDisallow: /_review/\nSitemap: https://shanoelpress.com/sitemap.xml\n",
    )
    write(
        ROOT / "_config.yml",
        "# GitHub Pages / Jekyll: keep review screenshots off the published site.\n"
        "exclude:\n"
        "  - _review\n"
        "  - scripts\n",
    )
    nojekyll = ROOT / ".nojekyll"
    if nojekyll.exists():
        nojekyll.unlink()


def main() -> None:
    catalog = load_json(DATA / "catalog.json")
    links = load_json(DATA / "links.json")
    asins = [b["asin"] for b in catalog["live_books"]]
    optimize_covers(asins)
    make_favicon()
    make_og("home", "ShaNoelPress", "Independent publisher", "B0FHWW48QP")
    make_og("jamie-tickle", "Jamie Tickle", "This or That books for kids", BRAND_COVER["jamie-tickle"])
    make_og("pippa-bramble", "Pippa Bramble", "Word search books for kids", BRAND_COVER["pippa-bramble"])
    make_og("tarin-vale", "Tarin Vale", "The Anywhere Worker", BRAND_COVER["tarin-vale"])
    make_og("parker-ashridge", "Parker Ashridge", "Word search gifts", BRAND_COVER["parker-ashridge"])
    make_og("privacy", "ShaNoelPress", "Privacy", None)
    write(ROOT / "index.html", build_home(catalog))
    for brand in catalog["brands"]:
        write(ROOT / brand["slug"] / "index.html", build_brand(catalog, links, brand))
    write(ROOT / "privacy" / "index.html", build_privacy())
    build_seo()
    print("Built site pages")


if __name__ == "__main__":
    main()
