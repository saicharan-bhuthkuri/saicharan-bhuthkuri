# Documentation — Saicharan Bhuthkuri Profile System

Welcome to the documentation for the **`saicharan-bhuthkuri/saicharan-bhuthkuri`** GitHub profile repository.

This project powers **three synchronized views** styled after [saivortex.web.app](https://saivortex.web.app/), all automatically refreshed every 30 minutes via GitHub Actions:

1. **Profile [`README.md`](../README.md)** — Auto-switching PC (`900px`) and mobile (`420px`) GitHub profile rendered directly on `github.com/saicharan-bhuthkuri`.
2. **Dedicated [`MOBILE.md`](../MOBILE.md)** — Standalone mobile-width view using GitHub's native theme switching.
3. **Interactive GitHub Pages site ([`docs/`](../docs/index.html))** — Full HTML/CSS/JS version with smooth animated accordions (zero `▸` triangles), dark/light toggle, live repository search, and automatic responsiveness.

---

## Documentation Map

### Core Overview
| Guide | What It Covers |
| --- | --- |
| [ARCHITECTURE.md](./ARCHITECTURE.md) | End-to-end architecture, directory structure, data flow, SVG pipeline, and file map |
| [DESIGN-SYSTEM.md](./DESIGN-SYSTEM.md) | Exact SaiVortex CSS tokens, dark/light palettes, typography, emblem geometry, and animations |
| [RESPONSIVE-AND-GITHUB-LIMITS.md](./RESPONSIVE-AND-GITHUB-LIMITS.md) | GitHub Markdown limits, `<themed-picture>` behavior, auto PC/mobile workaround, and `<details>` constraints |
| [GITHUB-PAGES.md](./GITHUB-PAGES.md) | How the interactive `docs/` site works, offline/online data loading, accordions, and deployment steps |

### Deep Technical Reference
| Guide | What It Covers |
| --- | --- |
| [SVG-CATALOG.md](./SVG-CATALOG.md) | Complete inventory of all `169` SVG files in `.github/assets/`, dimensions, variants, and usage |
| [API-AND-DATA-PIPELINE.md](./API-AND-DATA-PIPELINE.md) | Exact REST endpoints, verbatim GraphQL queries, pagination, streak/mascot logic, and fallbacks |
| [SCRIPT-REFERENCE.md](./SCRIPT-REFERENCE.md) | Function-by-function index of `.github/scripts/update_readme.py` (`2,322` lines) with line numbers |
| [AUTOMATION.md](./AUTOMATION.md) | GitHub Actions 30-minute workflow, secrets, triggers, static vs generated files, and rebase tips |

### Build History, Operations & Help
| Guide | What It Covers |
| --- | --- |
| [HOW-IT-WAS-CREATED.md](./HOW-IT-WAS-CREATED.md) | Chronological build log grounded in real Git commits from `86c8a15` through `cd80c14` |
| [RECREATION-GUIDE.md](./RECREATION-GUIDE.md) | Step-by-step blueprint to rebuild this entire system from an empty GitHub profile repo |
| [CUSTOMIZATION.md](./CUSTOMIZATION.md) | How to update links, bio, LinkedIn count, colors, schedule, breakpoints, and safety rules |
| [TESTING-AND-VALIDATION.md](./TESTING-AND-VALIDATION.md) | Static validation rules, headless Chrome QA, `390px` iframe testing, and live HTML checks |
| [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) | 16 real bugs encountered during development with exact root causes and fixes |
| [FAQ.md](./FAQ.md) | Common questions and rationale behind key design and engineering decisions |
| [GLOSSARY.md](./GLOSSARY.md) | Plain-language definitions of GitHub, SVG, CSS, GraphQL, and workflow terms |

---

## High-Level System Overview

```mermaid
flowchart LR
  GH["GitHub REST & GraphQL APIs"] --> PY[".github/scripts/update_readme.py"]
  CRON["GitHub Actions (every 30 min / push / manual)"] --> PY
  PY --> SVG["Desktop & Mobile SVGs (.github/assets/*.svg)"]
  PY --> AUTO["Auto-Themed SVGs (*-auto.svg & *-auto-mobile.svg)"]
  PY --> DATA["Pages Data (docs/data.json & docs/data.js)"]
  SVG --> MOB["MOBILE.md"]
  AUTO --> RD["README.md"]
  DATA --> WEB["GitHub Pages (docs/index.html)"]
```

---

## Repository Snapshot

- **Owner:** Saicharan Bhuthkuri (`He/Him`, `@saicharan-bhuthkuri`)
- **Total SVG assets:** `169` files inside `.github/assets/` (`75` base/nav/social/legacy, `48` mobile-specific including `nav-mobile*.svg`, `46` merged `*-auto*.svg`)
- **Live data sync:** Every 30 minutes (`*/30 * * * *`), on push to `main`, or via manual `workflow_dispatch`
- **Why `documentation/` instead of `docs/`?** The `docs/` directory is reserved exclusively for the published **GitHub Pages** web app so Markdown docs do not mix with deployed site assets.
