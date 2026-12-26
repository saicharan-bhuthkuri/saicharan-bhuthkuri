# Design System — SaiVortex Theme

Every SVG card, pill button, and GitHub Pages component is matched to the design tokens extracted directly from **`https://saivortex.web.app/`** (`/assets/index-yfqv8EcW.css`), ensuring consistent branding across the website, GitHub profile, and interactive Pages site.

---

## Color Tokens

### Dark & Light Surfaces

| Token | Dark Theme (`[data-theme="dark"]`) | Light Theme (`[data-theme="light"]`) | Purpose |
| --- | --- | --- | --- |
| Background (`bg`) | `#030712` | `#f8fafc` | Hero & page canvas |
| Alt Surface (`bg_alt`) | `#090d16` | `#f1f5f9` | Footer & table header rows |
| Glass Card (`card`) | `#111827` (`0.72`–`0.88` opacity) | `#ffffff` (`0.88`–`0.92` opacity) | Card panels & pill surfaces |
| Inner Cell (`inner_cell`) | `#0b1220` | `#f8fafc` | Quote callout, tags, chart track |
| Border (`border`) | `#ffffff` at `9%`–`14%` | `#0f172a` at `9%`–`14%` | Hairline card edges |
| Top Specular (`specular`) | `#ffffff` at `10%` | `#ffffff` at `85%` | Subtle top glass rim highlight |
| Primary Text (`text_main`) | `#f9fafb` | `#0f172a` | Headings, values, repo names |
| Muted Text (`text_muted`) | `#9ca3af` | `#475569` | Body copy & subtitles |
| Dim Text (`text_dim`) | `#6b7280` | `#64748b` | Meta lines, timestamps, captions |

### Brand & Semantic Accents

| Accent | Primary | Dark Secondary | Light Secondary | Usage |
| --- | --- | --- | --- | --- |
| Teal | `#14b8a6` | `#2dd4bf` | `#0d9488` | Primary brand accent, Public repos, CTAs |
| Purple | `#7c3aed` | `#a78bfa` | `#6d28d9` | Secondary brand accent, Private repos, gradient end |
| Hybrid Gradient | `#14b8a6 → #7c3aed` | — | — | Hero surname, monogram ring, table divider |
| Green | `#10b981` | `#10b981` | `#10b981` | Availability dot, active streak metric |
| Pink | `#ec4899` | `#ec4899` | `#ec4899` | Branding card, Instagram pill, Private count |
| Blue | `#3b82f6` | `#3b82f6` | `#3b82f6` | AI & ML card, Public count |
| Star | `#fbbf24` | `#fbbf24` | `#f59e0b` | Repository star counters |

---

## Typography

- **Headings / UI / Pills:** `"Outfit", "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`
- **Body / Meta / Captions:** `"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`
- On GitHub Pages (`docs/index.html`), Google Fonts loads `Outfit` (500–800) and `Inter` (400–700).
- Inside standalone SVGs, system font fallbacks guarantee crisp rendering even in sandboxed browsers without external font downloads.

---

## Corner Radii & Glass Styling

- **Hero & large cards:** `rx="22"`–`24px`
- **Standard project & focus cards:** `rx="18"`–`22px`
- **Drawer / accordion bars:** `rx="16"`–`18px` with a `3px`–`3.5px` inset vertical accent bar (`x="7"`) so the stripe never clips against the rounded corner
- **Buttons, status indicators, language chips, nav & social pills:** full pill radius (`999px` or `height / 2`)
- **Light-mode elevation:** subtle drop shadow (`#0f172a` at `4.5%` opacity) offset `y + 4` in SVGs; layered `box-shadow` in `docs/styles.css`
- **Display-only banners:** `header`, `cta-banner`, and `footer` are intentionally **not** wrapped in `<a href>` inside `README.md`, so clicking decorative banners does not accidentally navigate away.

---

## Authentic SaiVortex 3D Isometric Hexagonal `S` Emblem

The brand mark is a **180°-rotationally symmetric 3D isometric hexagonal `S`** (NOT a `Z`):

- **Left ribbon (teal):** bright cyan-teal top-left facet (`#2dd4bf` → `#0d9488`), darker vertical-diagonal left wall, bright bottom-left wing.
- **Right ribbon (violet/purple):** recessed deep-violet inner shadow triangles (`#4c1d95` / `#5b21b6`), diagonal purple bar (`#9333ea` → `#7c3aed`), right vertical facet (`#6d28d9`), and bottom-right wing.
- **PCB traces (hero, navbar, footer):** 4 symmetrical teal circuit traces with hollow pads on the left and 4 purple traces on the right.
- **Social pill icon (`social-saivortex*.svg`):** Earlier versions accidentally drew a flat single-color hexagon with a `Z`-like zigzag path. It was replaced in commit `900e7a3` with the authentic miniature **core 3D hexagonal `S`** (`100×124` core scaled to `0.146` inside the `106×34` pill) with tucked polygon joins to prevent anti-aliasing hairline seams and brightened dark-mode stops so it pops on `#111827`.

---

## Animations

| Class / Name | Duration | Where Used | Effect |
| --- | --- | --- | --- |
| `blink` / `pulse` | `2.4s–2.6s` | Availability green status dot | Gentle opacity/scale pulse |
| `floatLogo` / `floatY` | `6s` | Hero SaiVortex emblem | Subtle vertical float (`-4px` to `-5px`) |
| `bob` | `3.2s` | Contribution companion mascot | Playful idle bounce (`-6px` to `-7px`) |
| `twinkle` | `3s` | Telemetry sky stars | Staggered star glow cycle |
| Accordion reveal | `0.38s` | `docs/styles.css` only | Smooth CSS Grid `0fr → 1fr` expansion + `180deg` chevron rotation |

---

## Mascot Companion Stages

In both `code-pet*.svg` and `docs/app.js`, the telemetry mascot reflects live contribution state:

| Stage | Condition | Visual |
| --- | --- | --- |
| `sleeping` | `quiet_days >= 14` | Closed curved eyes + `Zzz` label |
| `vivid` | `active_weeks >= 52` | Open bright eyes |
| `energized` | `streak_weeks >= 13` | Open bright eyes, full teal→purple streak bar |
| `active` | Default | Open bright eyes, live teal/purple streak slots |
