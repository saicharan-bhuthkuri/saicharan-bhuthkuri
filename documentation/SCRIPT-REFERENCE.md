# Script Reference — `.github/scripts/update_readme.py`

Complete function-by-function reference for `.github/scripts/update_readme.py` (**2,322 lines**, zero third-party dependencies, Python 3 standard library only).

---

## Module Constants & Configuration

| Symbol | Line | Type | Purpose |
| --- | ---: | --- | --- |
| `ASSETS_DIR` | 10 | `str` | Output directory (`".github/assets"`) |
| `FONT_HEAD` | 12 | `str` | Heading font stack (`"Outfit", "Plus Jakarta Sans", ...`) |
| `FONT_BODY` | 13 | `str` | Body font stack (`"Inter", ...`) |
| `THEMES` | 16 | `dict` | Complete `"dark"` and `"light"` token maps (surfaces, borders, text, accents, blob opacities, mascot sky colors) |
| `LANG_FALLBACK_COLORS` | 117 | `dict` | Fallback hex colors for 25 common languages when GraphQL omits a color |
| `ICON_PATHS` | 145 | `dict` | Inline 24×24 Lucide-style SVG path strings (`code`, `cpu`, `palette`, `brain`, `globe`, `cloud`, `folder`, `activity`, `lock`, `star`, `sparkles`, `layout`, `file`, `git`) |
| `SECTIONS` | 598 | `list` | Metadata tuples `(base_name, eyebrow, title, description)` for `section-01..03` |

---

## Utility & SVG Primitives

| Function | Line | Signature | Description |
| --- | ---: | --- | --- |
| `esc` | 163 | `esc(text: str) -> str` | HTML/XML-escapes text with `quote=True` (`&`, `<`, `>`, `"`, `'`) |
| `trunc` | 167 | `trunc(text: str, max_len: int) -> str` | Strips newlines/CR, trims whitespace, appends `…` when exceeding `max_len` |
| `format_date_plain` | 172 | `format_date_plain(iso_str: str) -> str` | Formats ISO timestamp prefix `YYYY-MM-DD` to `Mon DD, YYYY` (or `—`) |
| `lang_color` | 178 | `lang_color(lang: str, gh_colors: dict) -> str` | Returns `#hex` from GraphQL Linguist colors, else `LANG_FALLBACK_COLORS`, else `#14B8A6` |
| `write_svg` | 185 | `write_svg(base: str, theme_key: str, svg: str) -> None` | Writes `<base>.svg` (dark) or `<base>-light.svg` (light) inside `ASSETS_DIR` |
| `_parse_svg_parts` | 192 | `_parse_svg_parts(raw: str) -> tuple` | Extracts `(viewBox, width, height, css, body)` from a generated SVG string |
| `_scope_css` | 216 | `_scope_css(css: str, scope_cls: str) -> str` | Prefixes CSS class selectors with `.sv-dark` or `.sv-light` without mutating decimal values like `12.5px` |
| `build_auto_svgs` | 229 | `build_auto_svgs(bases: list) -> None` | Merges dark+light pairs (both desktop and `-mobile`) into single-file `*-auto*.svg` assets with `@media (prefers-color-scheme: dark)` |
| `card_rect` | 275 | `card_rect(t, x, y, w, h, rx=20, glow=False) -> str` | Emits rounded glass card rect, optional light-mode drop shadow, and top specular rim line |
| `icon_svg` | 294 | `icon_svg(name: str, color: str, size: int = 18) -> str` | Scales a 24×24 path from `ICON_PATHS` cleanly to `size` |
| `emblem_svg` | 303 | `emblem_svg(prefix: str, x, y, scale=1.0) -> str` | Renders the full SaiVortex 3D isometric hexagonal `S` emblem with 8 PCB traces and uniquely prefixed gradient IDs |
| `wrap_text` | 1244 | `wrap_text(text: str, max_chars: int, max_lines: int = 2) -> list` | Word-wraps titles/subtitles cleanly for narrow mobile cards without dropping trailing words |

---

## GitHub API Fetchers

| Function | Line | Returns | Notes |
| --- | ---: | --- | --- |
| `fetch_json` | 335 | Parsed JSON | Simple `urllib.request.urlopen` wrapper |
| `fetch_contributions_graphql` | 341 | `dict` | `{total, active_weeks, total_weeks, streak_weeks, quiet_days}` |
| `fetch_all_repo_languages_graphql` | 396 | `(byte_totals, repo_counts, gh_colors)` | Cursor-paginated GraphQL query across all owned repos |

---

## Desktop SVG Renderers (`900px` / `868px` / `440px`)

| Function | Line | Output Base | Notes |
| --- | ---: | --- | --- |
| `render_header` | 454 | `header` | `900×364` hero, handle, pulsing status pill, buttons, floating emblem, 2×2 metrics |
| `render_stats_bar` | 552 | `stats-bar` | `900×104` 5-column metric strip (`Active Weeks` if `total_stars == 0`) |
| `render_sections` | 605 | `section-01..03` | `900×94` centered eyebrow pill + title + subtitle |
| `render_about_bento` | 631 | `about-bento` | `900×266` SB monogram bio card + 2×2 focus cards |
| `render_public_card` | 713 | `pub-project-1..4` | `440×130` clickable public repo card (no description) |
| `render_private_projects` | 747 | `private-projects` | `900×132` (1–3 repos) or `900×268` (4 repos), no descriptions |
| `render_tech_stack` | 822 | `tech-stack` | `900×dynamic` segmented bar, top-6 legend, wrapping chips |
| `render_code_pet` | 891 | `code-pet` | `900×368` mascot sky scene, top-7 pills, 13-week streak blocks |
| `render_repo_table` | 1006 | `public-repos` / `private-repos` | `900×dynamic` 4-column table (`REPOSITORY`, `LANGUAGE`, `STARS`, `LAST ACTIVE`) |
| `render_summary_bar` | 1069 | `summary-public` / `summary-private` | `868×54` collapsible header bar with `x="7"` stripe and `▾` chevron |
| `render_social_linkedin_pill` | 1112 | `social-linkedin` | Dynamic-width `34px`-tall pill displaying `LinkedIn • {linkedin_followers}` |
| `render_cta_banner` | 1129 | `cta-banner` | `900×176` collaboration callout card (display-only) |
| `render_footer` | 1166 | `footer` | `900×100` emblem, bio summary, UTC sync timestamp |

---

## Mobile SVG Renderers (`420px` / `404px` / `260px`)

| Function | Line | Output Base | Notes |
| --- | ---: | --- | --- |
| `render_header_mobile` | 1264 | `header-mobile` | `420×620` compact top bar (`OPEN FOR WORK`), centered hero, full-width SaiVortex card |
| `render_sections_mobile` | 1358 | `section-01..03-mobile` | `420×98..112` wrapped 2-line descriptions (`max_chars=44`) |
| `render_about_bento_mobile` | 1390 | `about-bento-mobile` | `420×564` stacked bio card (2-row tags) + 2×2 focus grid |
| `render_public_card_mobile` | 1473 | `pub-project-1..4-mobile` | `260×168` compact card for 50% HTML table cells (~1.7× larger mobile text) |
| `render_private_projects_mobile` | 1515 | `private-projects-mobile` | `420×dynamic` single-column vertical stack |
| `render_stats_bar_mobile` | 1559 | `stats-bar-mobile` | `420×272` 2×2 cards + centered full-width 5th card |
| `render_tech_stack_mobile` | 1605 | `tech-stack-mobile` | `420×dynamic` `12px` bar, 2-column legend, wrapping chips |
| `render_code_pet_mobile` | 1676 | `code-pet-mobile` | `420×462` centered mascot, 2×3 language pills, full-width 13-week streak blocks |
| `render_repo_table_mobile` | 1788 | `public-repos-mobile` / `private-repos-mobile` | `420×dynamic` 2-line mobile rows (name + stars / auto-width lang pill + date) |
| `render_summary_bar_mobile` | 1847 | `summary-public-mobile` / `summary-private-mobile` | `404×62` drawer bar (`Tap to show or hide`) with `▾` chevron |
| `render_cta_banner_mobile` | 1890 | `cta-banner-mobile` | `420×250` centered 2-line heading + side-by-side buttons |
| `render_footer_mobile` | 1929 | `footer-mobile` | `420×158` centered emblem, info, UTC timestamp |

---

## Markdown & Web App Writers

| Function | Line | Purpose |
| --- | ---: | --- |
| `picture_tag` | 1194 | Emits `<picture>` with `<source media="(max-width: 640px)" srcset="...-auto-mobile.svg" />` and `<img src="...-auto.svg" width="100%" />` |
| `write_mobile_readme` | 1203 | Converts `README.md` into `MOBILE.md`, swapping `*-auto*.svg` back to `*-mobile.svg` / `*-mobile-light.svg` pairs for native GitHub theme switching |
| `nav_pill_link` | 1956 | Emits single-line `<a href><picture>...</picture></a>` nav pill using `<themed-picture>` dark/light assets |
| `build_header_links_md` | 1966 | Builds the `<!-- HEADER_LINKS:START -->` … `<!-- HEADER_LINKS:END -->` block |
| `write_pages_data` | 1984 | Emits `docs/data.json` and `docs/data.js` (`window.__PROFILE_DATA__`) |
| `main` | 2076 | Orchestrates API fetches, dual-theme desktop & mobile renders, `build_auto_svgs()`, `README.md` regex patching, `write_mobile_readme()`, and `write_pages_data()` |
