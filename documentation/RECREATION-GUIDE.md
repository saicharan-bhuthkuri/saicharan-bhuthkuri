# Recreation Guide — Build This From Scratch

A step-by-step blueprint for recreating this entire dual-theme, auto-switching, 30-minute synced GitHub profile and interactive Pages site in a new profile repository (`<username>/<username>`).

---

## Step 1: Prerequisites

- A GitHub profile repository named **exactly** the same as your GitHub username (public).
- A **Personal Access Token (classic)** with `repo` (for private repos) and `read:user` scopes (or fine-grained token with read access to owned repositories + profile metadata).
- Add the token as a repository secret:
  - **Settings → Secrets and variables → Actions → New repository secret**
  - Name: `GH_TOKEN`
  - Value: your PAT

---

## Step 2: Create the Repository Layout

```text
<username>/
├── README.md
├── MOBILE.md
├── docs/
│   ├── .nojekyll
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   ├── data.json
│   └── data.js
├── documentation/
└── .github/
    ├── workflows/
    │   └── update-readme.yml
    ├── scripts/
    │   └── update_readme.py
    └── assets/
```

---

## Step 3: Add the Design Tokens & Emblem

1. Define matching `dark` and `light` palettes inside `THEMES` in `.github/scripts/update_readme.py` and `[data-theme="dark"]` / `[data-theme="light"]` in `docs/styles.css`.
2. Add your SVG brand emblem helper (`emblem_svg(prefix, x, y, scale)`) — **always** prefix every `<linearGradient>`, `<radialGradient>`, and `<clipPath>` ID with `prefix` + theme name so merging dark and light layers never collides.

---

## Step 4: Implement `update_readme.py`

Build using Python 3 standard library only:
1. Fetch `/user`, paginated `/user/repos?affiliation=owner`, GraphQL `languages`, and GraphQL `contributionCalendar`.
2. Render desktop SVGs (`900px` wide) in both `"dark"` and `"light"`.
3. Render mobile SVGs (`420px` wide, `260px` for 2×2 public cards) in both `"dark"` and `"light"`.
4. Call `build_auto_svgs()` to merge every desktop & mobile dark/light pair into `*-auto.svg` and `*-auto-mobile.svg` using scoped `.sv-dark` / `.sv-light` CSS rules.
5. Patch `README.md` between `<!-- *:START -->` / `<!-- *:END -->` markers using `<picture><source media="(max-width: 640px)" srcset="...-auto-mobile.svg" /><img src="...-auto.svg" width="100%" /></picture>`.
6. Call `write_mobile_readme()` to output `MOBILE.md`.
7. Call `write_pages_data()` to emit `docs/data.json` and `docs/data.js`.

---

## Step 5: Generate Static Pill & Bio SVGs

Create static dark/light pairs once inside `.github/assets/`:
- `nav-*.svg` / `nav-*-light.svg`
- `social-*.svg` / `social-*-light.svg` (except `social-linkedin*.svg`, which Actions updates)
- `summary-bio*.svg`, `full-bio*.svg`, `label-public*.svg`, `label-private*.svg`

> Remember: move font rules into `<style>` blocks (no double quotes inside inline `style="..."` attributes) and escape `&` as `&amp;`.

---

## Step 6: Configure GitHub Actions

Create `.github/workflows/update-readme.yml`:
- Trigger on `schedule: cron: '*/30 * * * *'`, `workflow_dispatch`, and `push: branches: [ main ]`.
- Set `permissions: contents: write`.
- Run `python3 .github/scripts/update_readme.py` with `GH_TOKEN`, `USERNAME`, and `LINKEDIN_FOLLOWERS`.
- Commit and push `README.md MOBILE.md .github/assets/*.svg docs/data.json docs/data.js` whenever `git diff` is non-empty.

---

## Step 7: Build & Enable GitHub Pages (`docs/`)

1. Add an empty `docs/.nojekyll`.
2. Build `docs/index.html`, `docs/styles.css`, and `docs/app.js` using CSS Grid `0fr → 1fr` accordions, `@media` breakpoints, `localStorage` theme persistence, and `fetch('./data.json')` with `window.__PROFILE_DATA__` fallback.
3. Push to `main`.
4. Enable Pages once: **Settings → Pages → Source: `Deploy from a branch` → Branch: `main` / `/docs` → Save**.

---

## Step 8: Verify Everything Live

1. Run **Actions → Dynamic README Updater** and confirm green status.
2. Check `https://github.com/<username>` on both PC (`> 640px`) and phone (`≤ 640px`).
3. Inspect the HTML via `curl.exe -sL https://github.com/<username>` to confirm `<source media="(max-width: 640px)">` is intact.
4. Visit `https://<username>.github.io/<username>/` and test dark/light toggle, mobile menu, animated accordions, search, language filter, and email copy toast.
