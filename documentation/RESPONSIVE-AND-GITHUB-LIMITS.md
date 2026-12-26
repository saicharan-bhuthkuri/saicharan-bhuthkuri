# Responsive Design & GitHub Platform Limits

Building a rich, responsive GitHub profile `README.md` runs into strict security sanitization rules on GitHub.com. This document explains every limitation we encountered and the exact engineering solution used.

---

## GitHub Markdown Sanitization Limits

GitHub sanitizes all rendered Markdown HTML for security:

1. **No `<style>` tags, inline `style="..."`, or `<script>` tags** in `README.md` or `MOBILE.md`.
   - *Consequence:* Custom CSS hover states, button styling, responsive CSS grids, and JavaScript accordions cannot run directly in `README.md`.
   - *Workaround:* Render navigation pills, social buttons, drawer headers, bio cards, and project cards as dark/light SVG assets inside `.github/assets/`.
2. **Native `<details><summary>` triangle `▸` cannot be hidden.**
   - Hiding the marker requires CSS (`summary { list-style: none; }` or `summary::-webkit-details-marker { display: none; }`), which GitHub strips.
   - *Workaround:*
     - In `README.md` and `MOBILE.md`, `<details><summary>` keeps true in-place hide/unhide working for **Read Full Bio**, **Public Repositories**, and **Private Repositories**, with the themed bar sized to `width="96%" align="middle"` so the browser arrow stays vertically centered.
     - In the **GitHub Pages site (`docs/`)**, custom `<button aria-expanded>` + CSS Grid `0fr → 1fr` animations deliver smooth accordions with **zero `▸` triangles**.
3. **HTML `<table>` layouts do not collapse automatically.**
   - The 2×2 featured public project table (`<td width="50%">`) stays 2-column on mobile phones.
   - *Workaround:* `pub-project-1..4-auto-mobile.svg` uses a tighter `260×168` `viewBox` (instead of `440×130`), making text roughly **1.7× larger** inside each 50%-width cell on a `390px` phone screen while keeping all 4 cards individually clickable.

---

## The `<themed-picture>` Bug & Breakthrough Workaround

### What Went Wrong First (Commit `4339c6b`)
Originally, we tried combining viewport width and GitHub theme preference inside `<picture>`:

```html
<!-- BROKEN ON PC: GitHub <themed-picture> ignores max-width! -->
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="header-mobile.svg" />
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="header-mobile-light.svg" />
  <source media="(prefers-color-scheme: dark)" srcset="header.svg" />
  <source media="(prefers-color-scheme: light)" srcset="header-light.svg" />
  <img src="header.svg" width="100%" alt="Header" />
</picture>
```

Inspecting the live HTML served by `https://github.com/saicharan-bhuthkuri` revealed that GitHub wraps `<picture>` in `<themed-picture data-catalyst-inline="true">`. When `<source>` tags include `prefers-color-scheme`, GitHub's JavaScript ignores `max-width: 640px` and selects the **first** matching theme source — causing **PC browsers to display the tall mobile card**.

### How We Made Auto PC ↔ Mobile Work in `README.md` (Commit `98a2b76`)
Remove `prefers-color-scheme` from `<source media="...">` entirely, and move theme switching **inside each SVG**:

```html
<!-- WORKING: Pure browser media query, zero <themed-picture> hijack -->
<picture>
  <source media="(max-width: 640px)" srcset=".github/assets/header-auto-mobile.svg" />
  <img src=".github/assets/header-auto.svg" width="100%" alt="..." />
</picture>
```

Inside each `*-auto.svg` and `*-auto-mobile.svg`, both themes sit inside scoped `<g class="sv-light">` and `<g class="sv-dark">` groups controlled by:

```css
.sv-dark { display: none; }
.sv-light { display: inline; }
@media (prefers-color-scheme: dark) {
  .sv-dark { display: inline; }
  .sv-light { display: none; }
}
```

### Trade-Offs to Know

| Approach | Auto PC ↔ Mobile | Follows GitHub Theme Toggle | Follows OS/Browser Theme | Animated Accordions (No `▸`) |
| --- | :---: | :---: | :---: | :---: |
| `README.md` (`*-auto*.svg`) | Yes | No (pills still do) | Yes | No (native `<details>`) |
| `MOBILE.md` (`*-mobile*.svg`) | Mobile only | Yes | Yes | No (native `<details>`) |
| `docs/` (GitHub Pages) | Yes | Manual Sun/Moon toggle | Yes (initial default) | Yes |

### Live HTML Verification
After pushing `98a2b76`, fetching `https://github.com/saicharan-bhuthkuri` confirmed GitHub serves:

```html
<source media="(max-width: 640px)" srcset="/saicharan-bhuthkuri/saicharan-bhuthkuri/raw/main/.github/assets/header-auto-mobile.svg">
<img src="/saicharan-bhuthkuri/saicharan-bhuthkuri/raw/main/.github/assets/header-auto.svg" width="100%" alt="...">
```

Because no `prefers-color-scheme` source exists inside those `<picture>` elements, the browser handles the `640px` breakpoint natively:
- `> 640px` (PC / tablet landscape): renders wide `900px` cards.
- `≤ 640px` (phones): renders stacked `420px` cards (and compact `260px` 2×2 public cards).

---

## Navigation & Social Pills
The top navigation pills (`nav-*.svg`) and social buttons (`social-*.svg`) remain on standard `<themed-picture>` `(prefers-color-scheme: dark|light)` pairs because they already wrap cleanly across rows on phones at fixed heights (`height="30"` and `height="32"`).
