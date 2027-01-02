# ShaNoelPress

Publisher website for [shanoelpress.com](https://shanoelpress.com). The site is plain HTML, CSS, and a little JavaScript. GitHub Pages can serve the committed files with no build step.

## Pages

- `/` publisher home
- `/jamie-tickle/`, `/pippa-bramble/`, `/tarin-vale/`, `/parker-ashridge/`
- `/privacy/`

## Retailer links

All Amazon and TikTok Shop URLs live in `data/links.json`, keyed by ASIN or set SKU. After a URL changes, run `python3 scripts/build.py` so the baked-in buttons stay in sync. Pages also read `data/links.json` in the browser.

The three Jamie and Pippa 2-book sets stay labeled “Coming to TikTok Shop” until a URL is filled in for `JT-SETWN`, `JT-SETRT`, or `JT-SETCO`.

## Rebuild

Cover originals are not stored in this repo. To rebuild images, place the source JPEGs in `source-covers/` named by ASIN, then run:

```bash
python3 scripts/build.py
```

## Review

Do not enable GitHub Pages or the custom domain until the owner has reviewed this preview.

`_review/` holds compressed full-page screenshots for pull-request review. Delete that folder before merge. `_config.yml` and `robots.txt` keep it off the published site.
