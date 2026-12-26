# Architecture

This document explains how every piece of the profile system connects — from raw GitHub API data to rendered SVGs, Markdown files, and the interactive GitHub Pages app.

---

## Directory Structure

```text
saicharan-bhuthkuri/
├── README.md                              # Primary GitHub profile (auto PC ↔ mobile)
├── MOBILE.md                              # Standalone mobile-width Markdown view
├── documentation/                         # Technical documentation (this folder)
│   ├── README.md
│   ├── ARCHITECTURE.md
│   ├── DESIGN-SYSTEM.md
│   ├── RESPONSIVE-AND-GITHUB-LIMITS.md
│   ├── AUTOMATION.md
│   ├── HOW-IT-WAS-CREATED.md
│   ├── GITHUB-PAGES.md
│   └── CUSTOMIZATION.md
├── docs/                                  # GitHub Pages site root (Deploy from /docs)
│   ├── .nojekyll                          # Disables Jekyll processing on GitHub Pages
│   ├── index.html                         # Semantic markup, SVG emblems, layout shell
│   ├── styles.css                         # SaiVortex dark/light tokens, grid & accordion CSS
│   ├── app.js                             # Theme toggle, accordions, search, live renderer
│   ├── data.json                          # Live JSON fetched over HTTP(S)
│   └── data.js                            # window.__PROFILE_DATA__ fallback for file://
└── .github/
    ├── workflows/
    │   └── update-readme.yml              # 30-min cron + push + manual workflow
    ├── scripts/
    │   └── update_readme.py               # Fetches API data and regenerates all outputs
    └── assets/                            # 169 SVG assets
        ├── nav-*.svg / nav-*-light.svg    # Top navigation pill buttons
        ├── social-*.svg / social-*-light.svg # Social & contact pill buttons
        ├── <card>.svg / <card>-light.svg  # 900px desktop dual-theme cards
        ├── <card>-mobile.svg / -light.svg # 420px mobile dual-theme cards (260px pub cards)
        └── <card>-auto.svg / -auto-mobile.svg # Merged single-file dark/light SVGs
```

---

## Data Flow & Generation Pipeline

```mermaid
flowchart TD
  A["update_readme.py starts"] --> B["Fetch /user profile (REST)"]
  A --> C["Paginate /user/repos?affiliation=owner (REST)"]
  A --> D["Fetch repo languages & byte sizes (GraphQL)"]
  A --> E["Fetch contributionCalendar (GraphQL)"]
  B & C & D & E --> F["Classify owned repos: Public vs Private (exclude profile repo)"]
  F --> G["Render 900px desktop SVGs (dark & light)"]
  F --> H["Render 420px / 260px mobile SVGs (dark & light)"]
  G & H --> I["build_auto_svgs(): scope CSS & merge into *-auto*.svg"]
  I --> J["Patch README.md markers & generate MOBILE.md"]
  F --> K["write_pages_data(): emit docs/data.json & docs/data.js"]
```

---

## How Each Layer Works

### 1. API Data Collection (`.github/scripts/update_readme.py`)
- Uses Python standard library only (`urllib.request`, `json`, `re`, `html`, `collections.Counter`, `datetime`) — **zero external `pip` dependencies**, keeping GitHub Actions fast and reliable.
- Excludes the profile repo (`saicharan-bhuthkuri`) from repository counts, language charts, and featured project cards.
- Splits repositories into `public_repos` and `private_repos`, sorted by `pushed_at` descending.
- Uses **GraphQL** for two queries REST cannot provide cleanly:
  - `contributionsCollection.contributionCalendar` — total yearly contributions, active weeks, total weeks, current consecutive-week streak (capped at `13` for the streak bar), and quiet days for mascot sleep state.
  - `repositories.languages` — exact byte totals across **all** owned repositories (including private repos when `GH_TOKEN` has `repo` scope) plus official GitHub Linguist hex colors.
- Gracefully falls back to REST language counting and safe defaults if GraphQL requests fail.

### 2. SVG Card Rendering
Every visual card is generated from scratch as clean vector SVG with exact coordinates, clip paths, radial glow blobs, glass border strokes, and subtle top specular highlights:

| Base Card | Desktop Size | Mobile Size | Content |
| --- | --- | --- | --- |
| `header` | `900×364` | `420×620` | Handle, status badge, hero intro, CTAs, SaiVortex card, 2×2 live stats |
| `section-01..03` | `900×94` | `420×98..112` | Section eyebrow pill, title, and wrapped subtitle |
| `about-bento` | `900×266` | `420×564` | SB monogram, bio summary, quote, skill tags, 4 focus cards |
| `summary-bio` | `868×54` | `404×62` | Static themed drawer bar for Full Bio |
| `full-bio` | `900×302` | `420×408` | Static full LinkedIn bio card |
| `label-public` / `label-private` | `900×28` | `420×30` | Static sub-section divider labels |
| `pub-project-1..4` | `440×130` | `260×168` | Top 4 recent public repos (clickable `<a>` links, no descriptions) |
| `private-projects` | `900×132/268` | `420×dynamic` | Up to 4 private repos (adaptive grid on PC, 1-col stack on mobile, no descriptions) |
| `summary-public` / `summary-private` | `868×54` | `404×62` | Collapsible toggle headers with live repo counts & `▾` chevron |
| `public-repos` / `private-repos` | `900×dynamic` | `420×dynamic` | Complete repo archive (4-col table on PC, 2-line rows on mobile, no descriptions) |
| `stats-bar` | `900×104` | `420×272` | 5 key metrics (5-col row on PC, 2×2 + full-width 5th on mobile) |
| `tech-stack` | `900×dynamic` | `420×dynamic` | Live byte-weighted language bar, top-6 legend, wrapping repo-count chips |
| `code-pet` | `900×368` | `420×462` | Animated mascot companion, top language pills, 13-week streak blocks |
| `cta-banner` | `900×176` | `420×250` | Display-only collaboration call-to-action card |
| `footer` | `900×100` | `420×158` | Emblem, name, roles, location, contact, UTC sync timestamp |

### 3. Auto-Themed SVG Merging (`build_auto_svgs`)
Instead of shipping separate `dark` and `light` `<source>` entries inside `README.md`, `build_auto_svgs()` combines each `<base>.svg` + `<base>-light.svg` pair into `<base>-auto.svg` (and likewise `<base>-auto-mobile.svg`).

1. Extracts `<svg>` attributes (`viewBox`, `width`, `height`), `<style>` blocks, and inner markup.
2. Scopes every CSS selector with `.sv-dark` or `.sv-light` using a regex that ignores decimal digits (so `12.5px` is never mutated).
3. Deduplicates shared `@keyframes` definitions.
4. Wraps both layers in `<g class="sv-light">` and `<g class="sv-dark">`, toggled by `@media (prefers-color-scheme: dark)`.

> All gradient, clipPath, and pattern IDs already include the theme suffix (`-dark` / `-light`), so merging both layers in one SVG causes zero ID collisions.

### 4. Marker-Based Markdown Patching
`update_readme.py` updates only bounded marker sections in `README.md`, preserving any manual edits outside those markers:

- `<!-- HEADER_LINKS:START -->` … `<!-- HEADER_LINKS:END -->`
- `<!-- PUBLIC_PROJECTS:START -->` … `<!-- PUBLIC_PROJECTS:END -->`
- `<!-- PRIVATE_PROJECTS:START -->` … `<!-- PRIVATE_PROJECTS:END -->`
- `<!-- REPO_LIST:START -->` … `<!-- REPO_LIST:END -->`

After updating `README.md`, `write_mobile_readme()` derives `MOBILE.md` automatically by swapping each `*-auto*.svg` `<picture>` block back to the `*-mobile.svg` / `*-mobile-light.svg` pair with standard GitHub theme queries.

### 5. Interactive Web Layer (`docs/`)
`write_pages_data()` writes the same live profile snapshot into `docs/data.json` and `docs/data.js`, allowing `docs/index.html` to stay synced without ever hardcoding repository counts. See [GITHUB-PAGES.md](./GITHUB-PAGES.md) for details.
