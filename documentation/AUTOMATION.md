# Automation — GitHub Actions 30-Minute Auto-Sync

All live counts, repositories, languages, contribution streaks, and timestamps are updated automatically by [`.github/workflows/update-readme.yml`](../.github/workflows/update-readme.yml) running [`.github/scripts/update_readme.py`](../.github/scripts/update_readme.py).

---

## Workflow Triggers

```yaml
on:
  schedule:
    - cron: '*/30 * * * *' # Runs automatically every 30 minutes
  workflow_dispatch:       # Allows manual run from the Actions tab
  push:
    branches: [ main ]
```

- **Schedule (`*/30 * * * *`):** Runs every 30 minutes (UTC). Note that GitHub Actions scheduled jobs can experience a few minutes of queue delay during peak traffic.
- **Push to `main`:** Re-syncs SVGs, `MOBILE.md`, and `docs/data.*` whenever you push a change (for example, right after editing LinkedIn followers or layout code).
- **Manual run (`workflow_dispatch`):** Click **Actions → Dynamic README Updater → Run workflow** to force an immediate refresh.

---

## Environment Variables & Secrets

| Name | Source | Purpose |
| --- | --- | --- |
| `GH_TOKEN` | Repository secret (`secrets.GH_TOKEN`) | Personal Access Token used to read public + **private** repos, GraphQL language bytes, and `contributionCalendar`. |
| `USERNAME` | `github.repository_owner` | Resolves to `saicharan-bhuthkuri`. |
| `LINKEDIN_FOLLOWERS` | Hardcoded `'4500+'` in `update-readme.yml` | Displayed in hero meta line and `social-linkedin*.svg` (changed from `vars.LINKEDIN_FOLLOWERS` in commit `900e7a3` to eliminate a VS Code workflow lint warning). |

> **Why LinkedIn isn't scraped:** LinkedIn blocks unauthenticated automated access behind login walls. Updating `LINKEDIN_FOLLOWERS` directly in the workflow keeps syncing reliable and compliant.

---

## Permissions & Commit Behavior

```yaml
permissions:
  contents: write
```

After Python finishes generating every output, the commit step runs:

```bash
git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"
git add README.md MOBILE.md .github/assets/*.svg docs/data.json docs/data.js
git diff --quiet && git diff --staged --quiet || (git commit -m "chore: auto-sync public & private repo index" && git push)
```

- If nothing changed, `git diff --quiet && git diff --staged --quiet` exits cleanly without creating an empty commit.
- Note that the timestamp inside `footer*.svg` and `docs/data.json` changes on each run (`Dec 26, 2026 HH:MM UTC`), so scheduled runs normally commit fresh metadata every 30 minutes.

---

## What `update_readme.py` Updates vs Leaves Alone

### Regenerated Automatically
- `header*.svg`, `stats-bar*.svg`, `section-01..03*.svg`, `about-bento*.svg`
- `pub-project-1..4*.svg`, `private-projects*.svg`
- `public-repos*.svg`, `private-repos*.svg`
- `summary-public*.svg`, `summary-private*.svg`
- `tech-stack*.svg`, `code-pet*.svg`, `cta-banner*.svg`, `footer*.svg`
- `social-linkedin.svg` / `social-linkedin-light.svg`
- All `46` merged `*-auto.svg` / `*-auto-mobile.svg` files via `build_auto_svgs()`
- `README.md` marker blocks (`HEADER_LINKS`, `PUBLIC_PROJECTS`, `PRIVATE_PROJECTS`, `REPO_LIST`)
- `MOBILE.md` (derived from `README.md`)
- `docs/data.json` and `docs/data.js`

### Static (Never Overwritten by Actions)
- `social-github*.svg`, `social-saivortex*.svg`, `social-portfolio*.svg`, `social-instagram*.svg`, `social-email*.svg`
- `nav-*.svg` (pill assets)
- `summary-bio*.svg` (dark, light, mobile — auto pair *is* rebuilt from them)
- `full-bio*.svg` (dark, light, mobile — auto pair *is* rebuilt from them)
- `label-public*.svg`, `label-private*.svg`
- `docs/index.html`, `docs/styles.css`, `docs/app.js`, `docs/.nojekyll`
- Everything in `documentation/`

---

## API Calls & Error Resilience

1. **Profile:** `GET https://api.github.com/user` (falls back to `/users/{USERNAME}` if needed).
2. **Repositories:** Paginated `GET /user/repos?affiliation=owner&per_page=100&page=N&sort=pushed`.
3. **Languages:** Paginated GraphQL query on `user.repositories.languages` summing exact byte sizes across all owned repos (excluding the profile repo itself) and capturing official Linguist colors. Falls back to REST `language` field counts if GraphQL fails.
4. **Contributions:** GraphQL query on `contributionsCollection.contributionCalendar` computing total yearly contributions, active weeks, total weeks, consecutive-week streak (up to `13`), and quiet days since last activity. Falls back to safe counts if GraphQL fails.

---

## Avoiding Push Conflicts with Bot Commits

Because `github-actions[bot]` pushes to `main` every 30 minutes, always pull/rebase before pushing local edits:

```bash
git pull --rebase origin main
git push origin main
```

If a conflict occurs on generated SVGs like `summary-*-mobile*.svg`, keep your local version when rebasing:

```bash
git checkout --theirs .github/assets/summary-*.svg
git add .github/assets/summary-*.svg
git rebase --continue
```
