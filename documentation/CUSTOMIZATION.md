# Customization & Maintenance Guide

This guide covers every common update you might want to make without breaking auto-sync, dual themes, or mobile layouts.

---

## 1. Update LinkedIn Follower Count

Edit line 23 of [`.github/workflows/update-readme.yml`](../.github/workflows/update-readme.yml):

```yaml
LINKEDIN_FOLLOWERS: '4500+'
```

Push to `main` (or trigger **Actions → Dynamic README Updater → Run workflow**). The script automatically updates:
- `header*.svg` & `header-auto*.svg`
- `social-linkedin*.svg` (auto-widens pill to fit text cleanly)
- `docs/data.json` & `docs/data.js`

---

## 2. Change Social Links or Email

Update the links in all three places so every view stays consistent:
- [`README.md`](../README.md) — social pill `<a href="...">` tags
- [`MOBILE.md`](../MOBILE.md) — automatically regenerated from `README.md` on next run
- [`docs/index.html`](../docs/index.html) & `.github/scripts/update_readme.py` (`write_pages_data`) — website URLs and `data-email`

Current configured links:
- **LinkedIn:** `https://www.linkedin.com/in/saicharan-bhuthkuri/`
- **GitHub:** `https://github.com/saicharan-bhuthkuri`
- **SaiVortex:** `https://saivortex.web.app`
- **Portfolio:** `https://saicharan-portfolio-v-2.vercel.app`
- **Instagram:** `https://www.instagram.com/itz.charan_9`
- **Email:** `saivortex.dev@gmail.com`

---

## 3. Change the Auto-Sync Schedule

Edit line 5 of [`.github/workflows/update-readme.yml`](../.github/workflows/update-readme.yml):

| Schedule | Cron Expression |
| --- | --- |
| Every 30 minutes (current) | `'*/30 * * * *'` |
| Every 1 hour | `'0 * * * *'` |
| Every 6 hours | `'0 */6 * * *'` |
| Daily at midnight UTC | `'0 0 * * *'` |

---

## 4. Customize Theme Colors

- **For all SVGs (`README.md` & `MOBILE.md`):** edit the `THEMES["dark"]` and `THEMES["light"]` dictionaries at the top of [`.github/scripts/update_readme.py`](../.github/scripts/update_readme.py).
- **For the interactive GitHub Pages site:** edit the CSS variables inside `[data-theme="dark"]` and `[data-theme="light"]` at the top of [`docs/styles.css`](../docs/styles.css).

Push to `main` so GitHub Actions regenerates all desktop, mobile, and `*-auto*.svg` cards with the updated palette.

---

## 5. Edit Your Bio Text

- **Compact summary card (`about-bento*.svg`):** edit `render_about_bento()` and `render_about_bento_mobile()` in `.github/scripts/update_readme.py`.
- **Expanded full bio card (`full-bio*.svg`):** these 4 SVG files (`full-bio.svg`, `full-bio-light.svg`, `full-bio-mobile.svg`, `full-bio-mobile-light.svg`) are static — edit them directly, then run `update-readme.yml` (push or manual run) so `build_auto_svgs()` refreshes `full-bio-auto*.svg`.
- **GitHub Pages bio:** edit the matching HTML inside `#about` and `#panel-bio` in [`docs/index.html`](../docs/index.html).

---

## 6. Change the Mobile Breakpoint

- **GitHub `README.md`:** change `max-width: 640px` inside `picture_tag()` and `write_mobile_readme()` in `.github/scripts/update_readme.py`, and update existing `<source media="(max-width: 640px)">` lines in `README.md`.
- **GitHub Pages (`docs/`):** adjust `@media (max-width: 840px)` (tablet/single-column switch) and `@media (max-width: 560px)` (phone polish) in [`docs/styles.css`](../docs/styles.css).

---

## 7. Keep Repo Descriptions Hidden

By design, **no repository descriptions** appear anywhere:
- `render_public_card` / `render_public_card_mobile`
- `render_private_projects` / `render_private_projects_mobile`
- `render_repo_table` / `render_repo_table_mobile`
- `docs/data.json` & `docs/app.js`

---

## 8. Editing Rules & Safety Checks

When modifying `.github/scripts/update_readme.py` or SVGs:

1. **Escape XML entities:** Always escape `&` as `&amp;` outside XML comments (use `esc(...)` helper in Python).
2. **Double braces in Python f-strings:** Inside SVG `<style>` blocks, write `{{` and `}}` so Python does not evaluate CSS blocks as expressions.
3. **Avoid backslashes in f-string `{...}` expressions:** Keeps compatibility with Python 3.11 and earlier.
4. **Unique SVG IDs per theme:** Always suffix `<linearGradient>`, `<radialGradient>`, and `<clipPath>` IDs with `{t["name"]}` (`dark`/`light`) so `build_auto_svgs()` never creates ID collisions.
5. **No unescaped double quotes inside XML attributes:** Prefer `<style>.cls { font: ... "Outfit" ...; }</style>` instead of inline `style="font: ... "Outfit" ..."`.
6. **Pull before pushing:** Remember `github-actions[bot]` pushes every 30 minutes — run `git pull --rebase origin main` before `git push origin main`.
