# API & Data Pipeline Reference

This document details every GitHub REST and GraphQL call made by [`.github/scripts/update_readme.py`](../.github/scripts/update_readme.py), how raw responses are processed, and what fallback behavior protects the workflow from transient errors.

---

## Authentication Headers

Every request uses:

```python
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
}
```

- `token` comes from `os.environ["GH_TOKEN"]` (configured via GitHub secret `secrets.GH_TOKEN`).
- `user` comes from `os.environ["USERNAME"]` (automatically injected from `${{ github.repository_owner }}`).
- GraphQL calls add `"Content-Type": "application/json"`.

---

## 1. Profile Lookup (REST)

- **Primary:** `GET https://api.github.com/user`
  - Returns full authenticated profile including `name`, `followers`, `blog`, `location`.
- **Fallback (on any exception):** `GET https://api.github.com/users/{user}`
  - Public profile endpoint used if `/user` fails.

---

## 2. Owned Repository Pagination (REST)

- **Endpoint:** `GET https://api.github.com/user/repos?affiliation=owner&per_page=100&page={page}&sort=pushed`
- Loops `page = 1, 2, ...` until an empty JSON array `[]` is returned.
- **Why `/user/repos` instead of `/users/{user}/repos`?** Only `/user/repos` with an authenticated token returns **private** repositories alongside public ones.
- **Sorting & Filtering:**
  ```python
  repos.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
  all_owned = [r for r in repos if r["name"] != user]
  public_repos = [r for r in all_owned if not r["private"]]
  private_repos = [r for r in all_owned if r["private"]]
  total_stars = sum(r.get("stargazers_count", 0) for r in repos)
  ```
  - The profile README repository (`saicharan-bhuthkuri`) is excluded from `all_owned`, featured cards, and language charts so repo metrics reflect real projects.
  - Note: `total_stars` sums across `repos` (all returned owned repos).

---

## 3. All-Repo Languages & Official Colors (GraphQL)

Function: `fetch_all_repo_languages_graphql(user, headers)`

```graphql
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER) {
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        name
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
  }
}
```

### How It Processes Results
- Paginates via `cursor` while `pageInfo.hasNextPage` is `true`.
- Skips the profile repo (`repo["name"] == user`).
- Accumulates two `collections.Counter` structures:
  - `byte_totals[lname] += edge["size"]` — true byte-weighted code distribution used for the segmented progress bar and legend percentages.
  - `repo_counts[lname] += 1` — number of repositories containing each language, shown on language chips.
- Captures official GitHub Linguist hex colors into `gh_colors[lname] = "#" + lcolor`.
- **Fallback color map (`LANG_FALLBACK_COLORS`):** Used only if GitHub omits a color for a language (e.g., `Markdown` → `#14B8A6`, `PowerShell` → `#38BDF8`, `Jupyter Notebook` → `#F37626`).
- **Fallback on GraphQL error:** Counts the primary REST `language` field per repo (`Counter((r.get("language") or "Other") for r in all_owned)`).

---

## 4. Contributions, Active Weeks & Streak (GraphQL)

Function: `fetch_contributions_graphql(user, headers)`

```graphql
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
  }
}
```

### Algorithms
- **Total yearly contributions:** `cal["totalContributions"]`.
- **Active weeks:** Number of calendar weeks where at least one day has `contributionCount > 0`.
- **Total weeks:** `len(weeks)` (typically `52` or `53`).
- **Current weekly streak:** Walks `reversed(weeks)` and counts consecutive active weeks until the first inactive week, capped at `13` (`min(streak_weeks, 13)`) to fit the 13-slot telemetry bar.
- **Quiet days:** Finds the most recent day with `contributionCount > 0` and computes `(today_utc - last_active_date).days`.
- **Mascot stage selection:**
  1. `quiet_days >= 14` → `"sleeping"` (closed eyes + `Zzz`)
  2. else `active_weeks >= 52` → `"vivid"`
  3. else `streak_weeks >= 13` → `"energized"`
  4. else → `"active"`
- **Fallback on GraphQL error:** Returns safe placeholder metrics derived from `len(all_owned)` so the workflow never aborts on a transient GraphQL timeout.

---

## 5. LinkedIn Follower Count

- Read from `os.environ.get("LINKEDIN_FOLLOWERS") or "4500+"`.
- Injected into:
  - `header*.svg` meta line (`4500+ LinkedIn • 12 GitHub`)
  - `social-linkedin*.svg` pill label (`LinkedIn  •  4500+`) with dynamic pill width `max(124, int(len(label) * 6.5 + 48))`
  - `docs/data.json` & `docs/data.js` (`linkedinFollowers`)

---

## 6. Featured Cards Padding Logic

- **Public top 4 (`pub_top`):** Takes `public_repos[:4]`. If fewer than 4 public repos exist, pads remaining slots with a placeholder pointing to `https://github.com/{user}`.
- **Private top 4 (`private_repos[:4]`):**
  - On desktop `private-projects.svg`: `1–3` repos render as a single adaptive horizontal row (`total_h = 132`); `4` repos switch to a `2×2` grid (`total_h = 268`).
  - On mobile `private-projects-mobile.svg`: always stacks 1 column vertically (`ch = 120`, `gap = 12`).
  - If `0` private repos exist, renders a single `"No private repos"` placeholder card.

---

## 7. Stats Bar 5th Slot Logic

In both `render_stats_bar()` and `render_stats_bar_mobile()` (and `docs/app.js`):
- If `total_stars > 0`: displays **`Total Stars`** (star icon, amber `#fbbf24` / `#f59e0b`).
- If `total_stars == 0`: displays **`Active Weeks`** (`{active_weeks}/{total_weeks}`, activity icon, green `#10b981`).

---

## 8. Generated Data Outputs (`docs/`)

`write_pages_data()` serializes the processed snapshot twice:
1. **`docs/data.json`** — pretty-printed (`indent=2`) for HTTP(S) `fetch('./data.json', { cache: 'no-store' })`.
2. **`docs/data.js`** — single-line `window.__PROFILE_DATA__ = {...};` fallback so `docs/index.html` renders cleanly when opened directly via `file://`.
