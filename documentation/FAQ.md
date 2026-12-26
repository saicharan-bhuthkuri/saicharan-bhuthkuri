# Frequently Asked Questions (FAQ)

### Why are there two folders: `docs/` and `documentation/`?
- **`docs/`** is reserved by GitHub Pages as the published web root (`index.html`, `styles.css`, `app.js`, `data.json`, `data.js`, `.nojekyll`).
- **`documentation/`** holds all human-readable Markdown documentation so guides stay organized without cluttering the deployed website directory.

### Why don't project cards or archive tables show repository descriptions?
By personal preference (implemented in commit `1b89783`), descriptions were intentionally omitted from all featured cards, tables, and `docs/data.json` so the profile stays compact, scannable, and uncluttered.

### Why doesn't clicking the Hero, CTA, or Footer navigate to the website?
In `README.md`, decorative banners (`header`, `cta-banner`, `footer`, `public-repos`) are intentionally **not** wrapped in `<a href>`. Only real buttons, nav pills, social pills, and featured public repo cards navigate when clicked.

### Why is `LINKEDIN_FOLLOWERS` hardcoded to `'4500+'` instead of fetched live?
LinkedIn blocks automated unauthenticated scraping behind login walls. Setting `LINKEDIN_FOLLOWERS` in `.github/workflows/update-readme.yml` keeps the workflow reliable, fast, and compliant — and avoids the VS Code lint warning caused by undeclared `vars.*` contexts.

### Why does `README.md` still have the tiny black `▸` arrow while GitHub Pages does not?
GitHub strips all `<style>` blocks and inline `style="..."` CSS from Markdown files, and hiding the native `<summary>` arrow requires CSS (`list-style: none` / `::-webkit-details-marker`). GitHub Pages serves full HTML/CSS/JS, allowing smooth animated accordions with zero `▸`.

### Why do auto-switching cards follow OS theme instead of GitHub's theme toggle?
Combining `max-width: 640px` and `prefers-color-scheme` inside `<picture>` causes GitHub's `<themed-picture>` JS to ignore `max-width` and break PC. Keeping **only** `media="(max-width: 640px)"` lets browsers switch PC ↔ mobile natively while dark/light CSS inside each `*-auto*.svg` follows the OS/browser `prefers-color-scheme`.

### Why does VS Code dark preview sometimes show light SVGs?
VS Code's Markdown preview evaluates `prefers-color-scheme` using your OS color theme rather than the editor theme. If Windows is set to Light mode while VS Code is Dark, light variants display in preview (whereas GitHub.com switches properly).

### Why keep `MOBILE.md` if `README.md` now auto-switches?
`MOBILE.md` remains as a clean standalone mobile view that uses GitHub's native `<themed-picture>` theme toggle (useful if you ever explicitly want mobile cards on a wide screen or inside a viewer that ignores `max-width` inside `<picture>`).

### Why do both `docs/data.json` and `docs/data.js` exist?
- `docs/data.json` is fetched cleanly via HTTP(S) on GitHub Pages with `cache: 'no-store'`.
- `docs/data.js` assigns the same object to `window.__PROFILE_DATA__` so opening `docs/index.html` directly from disk (`file://`) works offline without browser CORS errors.

### Does the GitHub Actions bot touch `social-saivortex*.svg`?
No. `update_readme.py` only regenerates `social-linkedin*.svg` dynamically; your authentic 3D hexagonal `S` emblem inside `social-saivortex.svg` / `social-saivortex-light.svg` is static and preserved permanently across every run.

### Why did `git push` get rejected?
Most likely `github-actions[bot]` pushed an auto-sync commit within the last 30 minutes. Run `git pull --rebase origin main` before pushing again.

### Can private repo code or names leak?
No source code is ever read or committed. Only repo names, primary language, star count, and last-pushed date are rendered when `GH_TOKEN` grants access (and no descriptions). Remember: this profile repository itself is **public**, so anything rendered into `README.md`, `MOBILE.md`, SVGs, or `docs/data.json` is publicly visible. If you ever want a private repo completely hidden from your profile, filter it out in `update_readme.py`!
