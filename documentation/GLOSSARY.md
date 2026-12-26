# Glossary

Plain-language definitions of key concepts and technologies used throughout this repository.

| Term | Meaning in This Project |
| --- | --- |
| **`<picture>` / `<source>`** | Standard HTML elements allowing a browser to choose between multiple image URLs based on `media` queries such as `(max-width: 640px)`. |
| **`<themed-picture>`** | GitHub's custom HTML wrapper element around `<picture>` tags in Markdown. Evaluates `prefers-color-scheme` to match GitHub's theme toggle — and ignores `max-width` when both are combined in the same `<source>`. |
| **`prefers-color-scheme`** | CSS media feature reporting whether the user's system/browser prefers `dark` or `light` colors. |
| **SVG `viewBox`** | Coordinate grid (`min-x min-y width height`) defining an SVG's internal aspect ratio and scaling cleanly to any pixel size without blur. |
| **Scoped CSS (`.sv-dark` / `.sv-light`)** | Prefixing CSS selectors inside merged `*-auto*.svg` files so dark and light styles never overwrite each other. |
| **CSS Grid `0fr → 1fr` Accordion** | Modern pure-CSS technique for smoothly animating unknown-height collapsible panels (`docs/styles.css`) without hardcoded `max-height` hacks. |
| **`<details>` / `<summary>`** | Built-in HTML accordion element allowed by GitHub Markdown; provides native click-to-toggle behavior with a browser-drawn `▸` marker that cannot be hidden without CSS. |
| **Specular Highlight** | Subtle 1px translucent white line along the top edge of glass cards mimicking light reflecting off frosted glass. |
| **Linguist Colors** | GitHub's official hex color palette mapping programming languages (e.g., JavaScript `#f1e05a`, TypeScript `#3178c6`, Python `#3572A5`). |
| **GraphQL Cursor Pagination** | Fetching large lists in chunks using `first: 100`, `after: $cursor`, and `pageInfo.endCursor` until `hasNextPage` is `false`. |
| **Cron Expression (`*/30 * * * *`)** | Standard 5-field schedule format (`min hour day month weekday`) instructing GitHub Actions to run every 30 minutes. |
| **`workflow_dispatch`** | GitHub Actions trigger enabling manual one-click runs from the **Actions** tab. |
| **`.nojekyll`** | Empty marker file inside `docs/` that tells GitHub Pages to serve raw HTML/CSS/JS files directly without running Jekyll. |
| **CORS on `file://`** | Browser security rule blocking `fetch()` requests to local sibling files when opened via `file://`, solved here by `docs/data.js`. |
| **`git pull --rebase`** | Replays local commits cleanly on top of newer remote commits (like the 30-minute bot sync) to keep Git history linear. |
| **PAT (`GH_TOKEN`)** | GitHub Personal Access Token stored as a repository secret so the workflow can query owned private repos and contribution calendars. |
