# How It Was Created — Project Timeline

This log traces how the profile repository evolved step by step using actual Git commits on `main` (excluding routine `chore: auto-sync` bot commits).

---

## Phase 1: Initial Redesign Matching `saivortex.web.app`

- **`86c8a15`** — Redesigned `README.md` and generated dual-theme (dark & light) SVG assets using exact CSS tokens, gradients, typography, and ambient blobs extracted from `https://saivortex.web.app/`. Rewrote `.github/scripts/update_readme.py` to fetch live GitHub REST + GraphQL telemetry with zero external dependencies.
- **`1b89783`** — Refocused the layout as a personal GitHub profile/intro instead of an agency landing page: separated **Public** (`2×2` clickable repo cards) and **Private** (`private-projects*.svg` adaptive grid) sections, and removed descriptions from every project card and archive table.

---

## Phase 2: Personal Branding & Layout Reorganization

- **`9577675`** — Integrated personal LinkedIn bio, `He/Him` pronouns, `FREELANCE & INTERNSHIPS` status badge (widened so the pulsing green dot never grazes the letter `F`), `Read Full Bio` drawer, and personal LinkedIn URL (`https://www.linkedin.com/in/saicharan-bhuthkuri/`).
- **`8d18f9b`** — Reorganized `README.md` into 3 cohesive sections (removing duplicate top stats and placing social links above the fold):
  1. `01 About Me`
  2. `02 Public & Private Work` + archive drawers
  3. `03 Tech Stack & Git Stats` (`stats-bar`, `tech-stack`, `code-pet`)
- **`91635c9` / `35c53a5`** — Updated Instagram link to `https://www.instagram.com/itz.charan_9` (preserved across all subsequent updates).

---

## Phase 3: Custom Pills, Theme Accordions & Display-Only Banners

- **`44eb41e`** — Replaced plain blue underlined links with **24 custom SVG nav & social pills** (`nav-*.svg`, `social-*.svg` + `-light.svg` twins). Removed `<a href>` wrappers from display-only banners (`header`, `cta-banner`, `footer`, `public-repos`) so clicking decorative cards does not navigate away.
- **`c2d8cf1`** — Added SaiVortex-themed SVG drawer bars (`summary-bio*`, `summary-public*`, `summary-private*`), styled `full-bio*` card, and `label-public*` / `label-private*` dividers.
- **`85ee22b` (`b382cba`)** — Fixed the clipped left teal/purple accent stripe inside rounded `summary-*` SVG bars by moving it inward (`x="7"`) and shifting icon/text `+2px`.

---

## Phase 4: Higher-Frequency Sync, LinkedIn Count & Emblem Accuracy

- **`de0f0b0` (`7324b0c`)** — Increased GitHub Actions schedule to every hour (`0 * * * *`).
- **`5c3edb6` (`8422484`)** — Increased GitHub Actions schedule to every **30 minutes** (`*/30 * * * *`).
- **`a744e89` (`a6e19aa`)** — Added live-configurable LinkedIn follower count (`4,461`) to `social-linkedin*.svg` and `header*.svg`.
- **`6d26a5f` (`c93d41f`)** — Updated LinkedIn follower count to **`4500+`**.
- **`900e7a3`** — Replaced the incorrect `Z`-like placeholder hexagon icon inside `social-saivortex.svg` / `social-saivortex-light.svg` with the authentic **SaiVortex 3D isometric hexagonal `S` emblem**, and replaced `vars.LINKEDIN_FOLLOWERS` with literal `'4500+'` in `update-readme.yml` to clear VS Code's context lint warning.

---

## Phase 5: Mobile View, GitHub Quirks & Interactive GitHub Pages

- **`4339c6b`** — Built **46 dedicated mobile SVG assets** (`420px` stacked layout, `260×168` compact 2×2 public cards with larger text, 2-line mobile repo rows) and wired `(max-width: 640px) and (prefers-color-scheme: ...)` `<source>` tags into `README.md`.
- **`2ec9855`** — Live PC testing revealed GitHub's `<themed-picture>` ignores `max-width` when paired with `prefers-color-scheme`. Temporarily restored desktop-only `README.md`, created standalone `MOBILE.md` with `Mobile View` / `Desktop View` switcher pills, and removed `<details><summary>` triangles.
- **`6cf6822`** — Restored collapsible `<details><summary>` drawers for **Read Full Bio**, **Public Repositories**, and **Private Repositories** across both Markdown files, **and** built a full custom HTML/CSS/JS **GitHub Pages site inside `docs/`** (animated accordions with zero `▸`, automatic PC ↔ mobile CSS switching, dark/light toggle, search/filter, and `docs/data.json` + `docs/data.js` auto-sync).

---

## Phase 6: True Automatic PC ↔ Mobile Switching in `README.md`

- **`98a2b76`** — Solved automatic PC/mobile switching directly inside `README.md` by removing `prefers-color-scheme` from `<source media="...">` and moving dark/light CSS **inside** 46 merged `*-auto.svg` / `*-auto-mobile.svg` files (`build_auto_svgs()` with scoped `.sv-dark` / `.sv-light` rules). Verified live HTML served by GitHub keeps `<source media="(max-width: 640px)">` intact.
- **`cd80c14`** — Removed the now-redundant `Mobile View` pill from `README.md`'s navigation bar and `update_readme.py`.

---

## Tooling Notes

- **Local preview & validation:** Node.js v24 scripts validated all SVG references, unescaped `&` XML characters, and Python f-string safety (`validate.mjs`), while headless Chrome rendered pixel-level visual QA screenshots of dark/light desktop, `390px` mobile viewports, zoomed emblem facets, and open accordion states.
- **Zero-dependency production runtime:** `.github/scripts/update_readme.py` runs purely on Python 3's standard library in GitHub Actions (`ubuntu-latest`).
