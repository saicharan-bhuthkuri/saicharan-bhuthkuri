# Troubleshooting & Real Bug Post-Mortems

Every real issue encountered while building this repository — along with its exact root cause and fix.

---

## 1. PC Showed Mobile SVGs Instead of Desktop (`<themed-picture>`)
- **Symptom:** After pushing `<source media="(max-width: 640px) and (prefers-color-scheme: light)">` above desktop sources, desktop GitHub rendered the tall `420px` mobile header.
- **Root Cause:** GitHub wraps `<picture>` in `<themed-picture data-catalyst-inline="true">`, whose JS matches `prefers-color-scheme` while ignoring `max-width: 640px`, picking the first matching theme source.
- **Fix:** Removed `prefers-color-scheme` from `<source media="...">` in `README.md` and moved dark/light CSS inside 46 merged `*-auto.svg` / `*-auto-mobile.svg` files via `build_auto_svgs()` (commit `98a2b76`).

## 2. Broken Image Icons on Nav & Social Pills
- **Symptom:** Newly generated pill SVGs rendered as broken image icons in Chrome.
- **Root Cause:** Inline XML attribute `style="font: 600 11.5px "Outfit", ..."` contained unescaped double quotes, breaking XML parsing.
- **Fix:** Moved typography into `<style>.lbl { font: 600 11.5px "Outfit", ...; }</style>`.

## 3. Clipped Left Accent Stripe on Drawer Bars
- **Symptom:** The thin teal/purple vertical stripe on `summary-*.svg` got shaved along its top and bottom edges.
- **Root Cause:** Placed at `x="1" y="12" height="28"`, colliding with the outer card's `rx="16"` rounded corner curve.
- **Fix:** Moved stripe inward to `x="7" y="14" width="3" height="24" rx="1.5"` and shifted the icon/text `+2px` right (commit `85ee22b`).

## 4. Green Status Dot Grazing `F` in `FREELANCE & INTERNSHIPS`
- **Symptom:** Pulsing green circle in `header*.svg` sat too close to the `F`.
- **Fix:** Widened status pill from `x="706" width="170"` to `x="688" width="188"`, dot at `cx="705"`, centered text at `x="790"`.

## 5. `SaiVortex` Pill Icon Looked Like a `Z`
- **Symptom:** `social-saivortex*.svg` showed a flat teal hexagon with a `Z`-shaped zigzag stroke.
- **Root Cause:** Placeholder stroke path did not match the real 3D emblem.
- **Fix:** Replaced with the authentic isometric **3D hexagonal `S`** core polygon geometry (teal left / violet right with tucked joins to eliminate hairline seams and unique `sv-dark-*` / `sv-light-*` gradient IDs) (commit `900e7a3`).

## 6. VS Code Warning: `Context access might be invalid: LINKEDIN_FOLLOWERS`
- **Symptom:** Warning in `.github/workflows/update-readme.yml` line 23 on `${{ vars.LINKEDIN_FOLLOWERS || '4500+' }}`.
- **Root Cause:** GitHub Actions VS Code linter flags repository variables that are not declared in repo settings metadata.
- **Fix:** Set `LINKEDIN_FOLLOWERS: '4500+'` directly in the workflow env block (commit `900e7a3`).

## 7. Regex Corrupted Decimal Pixel Values in Auto SVGs
- **Symptom:** Naive CSS selector scoping regex `/(\.[a-zA-Z0-9_-]+)/g` would mutate `12.5px` into `12.sv-dark .5px`.
- **Fix:** Restricted selector matching to dots preceded by start-of-line, whitespace, or comma, followed by a letter: `/(^|[\s,])(\.[a-zA-Z][a-zA-Z0-9_-]*)/g`.

## 8. `section-02/03-mobile*.svg` Lost End of Subtitle
- **Symptom:** Second subtitle line ended abruptly at `"and"` / `"the"`.
- **Root Cause:** Earlier `wrap_text()` broke out of its loop after pushing line 1 and skipped remaining words when `len(lines) == max_lines - 1`.
- **Fix:** On the final allowed line, join all remaining words (`" ".join(words[i:])`) and only truncate if exceeding `max_chars + 10`; set `max_chars=44` for mobile section subtitles.

## 9. Tight Bottom Date Padding on `pub-project-1..4-mobile*.svg`
- **Symptom:** Date text at `y="143"` nearly touched the card border at `y="151"`.
- **Fix:** Increased height from `156` to `168` (`card_rect` height `162`), moving divider to `y="102"`, language dot/label to `121`/`125`, and date to `146`.

## 10. Mobile Horizontal Overflow in `docs/styles.css`
- **Symptom:** Grids pushed cards wider than `390px` on phone viewports.
- **Root Cause:** CSS Grid tracks default to `min-width: auto`, allowing long titles/pills to widen tracks past `1fr`, plus `.dot-sep` stayed visible after hiding `.hero-sub`.
- **Fix:** Switched tracks to `minmax(0, 1fr)`, added `min-width: 0` on direct grid children, hid `.dot-sep` and `.meta-dot` at `max-width: 560px`, and tightened mobile padding/font sizes.

## 11. Orphaned `<use href="#nav-tl" />` in `docs/index.html` Footer
- **Root Cause:** Referenced a `<linearGradient>` ID inside `<use>`, which is invalid for a drawable shape.
- **Fix:** Removed the `<use>` line and kept clean inline fills on the footer emblem polygons.

## 12. Local `file://` Preview Failed Fetching `docs/data.json`
- **Symptom:** Browsers block `fetch('./data.json')` from `file://` due to CORS rules.
- **Fix:** Emitted `docs/data.js` setting `window.__PROFILE_DATA__`, and fell back to it automatically in `docs/app.js` whenever `location.protocol` is not `http:` / `https:`.

## 13. Non-Fast-Forward Push / Rebase Conflicts with Bot Commits
- **Symptom:** `git push` rejected or rebase conflicted on `summary-*-mobile*.svg`.
- **Root Cause:** `github-actions[bot]` commits every 30 minutes to `main`.
- **Fix:** Always run `git pull --rebase origin main` before pushing; for regenerated SVG conflicts during rebase, run `git checkout --theirs <file>` → `git add <file>` → `git rebase --continue`.

## 14. Windows Chrome `--window-size=390,...` Still Clipped at ~500px
- **Root Cause:** Desktop Chrome on Windows enforces a ~500px minimum OS window width.
- **Fix:** Wrap local HTML previews inside `<iframe width="390">` on a wider page to test true `390px` mobile media queries.

## 15. `Unescaped &` False Positive Inside XML Comments
- **Root Cause:** Validation checked comments like `<!-- Outer Canvas & Ambient Glowing Blobs -->`.
- **Fix:** Strip `<!-- ... -->` comments before running the unescaped `&` regex.

## 16. Black `▸` Disclosure Triangle Still Visible on GitHub
- **Root Cause:** GitHub strips CSS (`list-style: none`, `::-webkit-details-marker`), so there is no way to hide `▸` on `<details><summary>` in `README.md`.
- **Solution:** Keep `<details><summary>` vertically centered at `96%` width in Markdown, or use the GitHub Pages site (`docs/`) for custom animated accordions with zero `▸`.
