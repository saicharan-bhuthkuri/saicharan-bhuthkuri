# SVG Asset Catalog (`.github/assets/`)

This catalog inventories every single one of the **169 SVG files** in `.github/assets/`, their variants, dimensions, generation status, and where they are used.

---

## Summary Breakdown

| Category | Families | Files per Family | Total Files |
| --- | ---: | ---: | ---: |
| Card SVGs (6 variants each) | 23 | 6 (dark, light, mobile, mobile-light, auto, auto-mobile) | `138` |
| Navigation pills (2 variants each) | 8 | 2 (dark, light) | `16` |
| Social & contact pills (2 variants each) | 6 | 2 (dark, light) | `12` |
| Legacy unused SVGs | — | — | `3` |
| **Total** | | | **`169`** |

Variant naming convention:
- `<base>.svg` — Desktop dark theme (source for `*-auto.svg`)
- `<base>-light.svg` — Desktop light theme (source for `*-auto.svg`)
- `<base>-mobile.svg` — Mobile dark theme (used by `MOBILE.md` and merged into `*-auto-mobile.svg`)
- `<base>-mobile-light.svg` — Mobile light theme (used by `MOBILE.md` and merged into `*-auto-mobile.svg`)
- `<base>-auto.svg` — Combined desktop SVG with scoped `.sv-dark` / `.sv-light` CSS (used by `README.md` at `> 640px`)
- `<base>-auto-mobile.svg` — Combined mobile SVG with scoped `.sv-dark` / `.sv-light` CSS (used by `README.md` at `≤ 640px`)

---

## 1. Responsive Card Families (23 × 6 = 138 files)

| Base Name | Desktop `viewBox` | Mobile `viewBox` | Updated By Actions? | Used In | Notes |
| --- | --- | --- | :---: | --- | --- |
| `header` | `900×364` | `420×620` | Yes | `README.md`, `MOBILE.md` | Non-clickable hero banner, emblem, live 2×2 stats, LinkedIn & GitHub followers |
| `section-01` | `900×94` | `420×98..112` | Yes | `README.md`, `MOBILE.md` | `01` — `PROFILE & BIO / About Me` |
| `section-02` | `900×94` | `420×98..112` | Yes | `README.md`, `MOBILE.md` | `02` — `PROJECTS / Public & Private Work` |
| `section-03` | `900×94` | `420×98..112` | Yes | `README.md`, `MOBILE.md` | `03` — `STACK & TELEMETRY / Tech Stack & Git Stats` |
| `about-bento` | `900×266` | `420×564` | Yes | `README.md`, `MOBILE.md` | SB monogram, LinkedIn quote, skill chips, 4 focus cards |
| `summary-bio` | `868×54` | `404×62` | Auto-pair only | `README.md`, `MOBILE.md` | Drawer header inside `<details><summary>` for Full Bio |
| `full-bio` | `900×302` | `420×408` | Auto-pair only | `README.md`, `MOBILE.md` | Full LinkedIn bio card & collaboration pills |
| `label-public` | `900×28` | `420×30` | Auto-pair only | `README.md`, `MOBILE.md` | `OPEN SOURCE • PUBLIC` eyebrow divider |
| `label-private` | `900×28` | `420×30` | Auto-pair only | `README.md`, `MOBILE.md` | `PRIVATE LABS • PRIVATE` eyebrow divider |
| `pub-project-1` | `440×130` | `260×168` | Yes | `README.md`, `MOBILE.md` | Most recently pushed public repo (clickable `<a>`, no description) |
| `pub-project-2` | `440×130` | `260×168` | Yes | `README.md`, `MOBILE.md` | 2nd most recent public repo (clickable `<a>`, no description) |
| `pub-project-3` | `440×130` | `260×168` | Yes | `README.md`, `MOBILE.md` | 3rd most recent public repo (clickable `<a>`, no description) |
| `pub-project-4` | `440×130` | `260×168` | Yes | `README.md`, `MOBILE.md` | 4th most recent public repo (clickable `<a>`, no description) |
| `private-projects` | `900×132` (≤3) or `900×268` (4) | `420×dynamic` | Yes | `README.md`, `MOBILE.md` | Adaptive private card strip (1-col stack on mobile, no descriptions) |
| `summary-public` | `868×54` | `404×62` | Yes | `README.md`, `MOBILE.md` | Collapsible header bar showing live public repo count |
| `public-repos` | `900×dynamic` | `420×dynamic` | Yes | `README.md`, `MOBILE.md` | Full public repo archive (4-col desktop, 2-line mobile rows, no descriptions) |
| `summary-private` | `868×54` | `404×62` | Yes | `README.md`, `MOBILE.md` | Collapsible header bar showing live private repo count |
| `private-repos` | `900×dynamic` | `420×dynamic` | Yes | `README.md`, `MOBILE.md` | Full private repo archive (4-col desktop, 2-line mobile rows, no descriptions) |
| `stats-bar` | `900×104` | `420×272` | Yes | `README.md`, `MOBILE.md` | 5 key counters (`Total Repos`, `Contributions`, `Public`, `Private`, `Active Weeks` / `Stars`) |
| `tech-stack` | `900×dynamic` | `420×dynamic` | Yes | `README.md`, `MOBILE.md` | Byte-weighted language bar, top-6 legend, wrapping repo-count chips |
| `code-pet` | `900×368` | `420×462` | Yes | `README.md`, `MOBILE.md` | Animated mascot, top language pills, 13-week streak blocks |
| `cta-banner` | `900×176` | `420×250` | Yes | `README.md`, `MOBILE.md` | Non-clickable collaboration banner |
| `footer` | `900×100` | `420×158` | Yes | `README.md`, `MOBILE.md` | Emblem, name, roles, location, contact, UTC sync timestamp |

---

## 2. Navigation Pills (8 × 2 = 16 files)

Rendered inside `<themed-picture>` `(prefers-color-scheme: dark|light)` at `height="30"`. All are static assets.

| Files | Size | Target / Purpose | Active? |
| --- | --- | --- | :---: |
| `nav-about.svg`, `nav-about-light.svg` | `72×32` | `#about` | `README.md`, `MOBILE.md` |
| `nav-projects.svg`, `nav-projects-light.svg` | `84×32` | `#projects` | `README.md`, `MOBILE.md` |
| `nav-archive.svg`, `nav-archive-light.svg` | `80×32` | `#archive` | `README.md`, `MOBILE.md` |
| `nav-stack.svg`, `nav-stack-light.svg` | `98×32` | `#stack` | `README.md`, `MOBILE.md` |
| `nav-connect.svg`, `nav-connect-light.svg` | `84×32` | `#connect` | `README.md`, `MOBILE.md` |
| `nav-site.svg`, `nav-site-light.svg` | `150×32` | `https://saivortex.web.app` (primary teal gradient pill) | `README.md`, `MOBILE.md` |
| `nav-desktop.svg`, `nav-desktop-light.svg` | `120×32` | `https://github.com/saicharan-bhuthkuri` | `MOBILE.md` only |
| `nav-mobile.svg`, `nav-mobile-light.svg` | `112×32` | Previously linked to `MOBILE.md` (removed from `README.md` nav in `cd80c14`) | Unused spare |

---

## 3. Social & Contact Pills (6 × 2 = 12 files)

Rendered inside `<themed-picture>` `(prefers-color-scheme: dark|light)` at `height="32"`.

| Files | Size | Target | Updated By Actions? | Notes |
| --- | --- | --- | :---: | --- |
| `social-linkedin.svg`, `social-linkedin-light.svg` | Dynamic (`≥124×34`) | `https://www.linkedin.com/in/saicharan-bhuthkuri/` | Yes | Shows `LinkedIn • 4500+` |
| `social-github.svg`, `social-github-light.svg` | `94×34` | `https://github.com/saicharan-bhuthkuri` | Static | Monochrome octocat mark |
| `social-saivortex.svg`, `social-saivortex-light.svg` | `106×34` | `https://saivortex.web.app` | Static | Authentic 3D isometric hexagonal `S` emblem (`sv-dark-*` / `sv-light-*` gradients) |
| `social-portfolio.svg`, `social-portfolio-light.svg` | `100×34` | `https://saicharan-portfolio-v-2.vercel.app` | Static | Purple globe icon |
| `social-instagram.svg`, `social-instagram-light.svg` | `110×34` | `https://www.instagram.com/itz.charan_9` | Static | Pink camera icon |
| `social-email.svg`, `social-email-light.svg` | `204×34` | `mailto:saivortex.dev@gmail.com` | Static | Purple envelope icon |

---

## 4. Legacy Unused SVGs (3 files)

Retained from earlier profile iterations and not referenced by `README.md`, `MOBILE.md`, or `docs/`:

- `dashboard-stats.svg`
- `dashboard-stats-light.svg`
- `streak-cards.svg`

Safe to delete if you want a slightly leaner `.github/assets/` folder (note: `validate.mjs` will continue passing either way because nothing references them).
