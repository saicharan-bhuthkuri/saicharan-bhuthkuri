import html
import json
import os
import re
import urllib.request
from collections import Counter
from datetime import datetime, timezone


SLUG_OVERRIDES = {
    "HTML": ("html5", "E34F26"),
    "CSS": ("css3", "1572B6"),
    "Shell": ("gnubash", "4EAA25"),
    "C#": ("csharp", "239120"),
    "C++": ("cplusplus", "00599C"),
    "Java": ("openjdk", "ED8B00"),
    "Vue": ("vuedotjs", "4FC08D"),
    "Jupyter Notebook": ("jupyter", "F37626"),
    "Python": ("python", "3776AB"),
    "TypeScript": ("typescript", "3178C6"),
    "JavaScript": ("javascript", "F7DF1E"),
    "PHP": ("php", "777BB4"),
    "Svelte": ("svelte", "FF3E00"),
    "Markdown": ("markdown", "14B8A6"),
    "Typst": ("typst", "239DAD"),
    "Go": ("go", "00ADD8"),
    "Rust": ("rust", "DEA584"),
    "Dart": ("dart", "0175C2"),
}


def get_lang_style(lang: str) -> tuple[str, str]:
    if lang in SLUG_OVERRIDES:
        return SLUG_OVERRIDES[lang]
    slug = re.sub(r"[^a-z0-9]", "", lang.lower()) or "code"
    return (slug, "14B8A6")


def format_date_plain(iso_str: str) -> str:
    if not iso_str:
        return "—"
    return datetime.strptime(iso_str[:10], "%Y-%m-%d").strftime("%b %d, %Y")


def trunc(text: str, max_len: int) -> str:
    text = (text or "").replace("\r", " ").replace("\n", " ").strip()
    return (text[: max_len - 1] + "…") if len(text) > max_len else text


def fetch_json(url: str, headers: dict):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read().decode())


def fetch_contributions_graphql(user: str, headers: dict) -> dict:
    query = """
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
    """
    payload = json.dumps({"query": query, "variables": {"login": user}}).encode("utf-8")
    gql_headers = {**headers, "Content-Type": "application/json"}
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=payload, headers=gql_headers, method="POST"
    )
    with urllib.request.urlopen(req) as res:
        data = json.loads(res.read().decode())
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    active_weeks = sum(
        1 for w in weeks if any(d["contributionCount"] > 0 for d in w["contributionDays"])
    )
    streak_weeks = 0
    for w in reversed(weeks):
        if any(d["contributionCount"] > 0 for d in w["contributionDays"]):
            streak_weeks += 1
        else:
            break
    all_days = [d for w in weeks for d in w["contributionDays"]]
    last_active_date = next(
        (d["date"] for d in reversed(all_days) if d["contributionCount"] > 0), ""
    )
    quiet_days = 0
    if last_active_date:
        quiet_days = (
            datetime.now(timezone.utc).date()
            - datetime.strptime(last_active_date, "%Y-%m-%d").date()
        ).days
    return {
        "total": cal["totalContributions"],
        "active_weeks": active_weeks,
        "total_weeks": len(weeks),
        "streak_weeks": min(streak_weeks, 13),
        "quiet_days": quiet_days,
    }


def fetch_all_repo_languages_graphql(
    user: str, headers: dict
) -> tuple[Counter, Counter, dict]:
    query = """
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
    """
    byte_totals: Counter = Counter()
    repo_counts: Counter = Counter()
    gh_colors: dict[str, str] = {}
    gql_headers = {**headers, "Content-Type": "application/json"}
    cursor = None

    while True:
        payload = json.dumps(
            {"query": query, "variables": {"login": user, "cursor": cursor}}
        ).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql", data=payload, headers=gql_headers, method="POST"
        )
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
        repo_conn = data["data"]["user"]["repositories"]
        for repo in repo_conn["nodes"]:
            if repo["name"] == user:
                continue
            for edge in repo["languages"]["edges"]:
                lname = edge["node"]["name"]
                lcolor = (edge["node"].get("color") or "").lstrip("#")
                byte_totals[lname] += edge["size"]
                repo_counts[lname] += 1
                if lcolor:
                    gh_colors[lname] = lcolor
        if not repo_conn["pageInfo"]["hasNextPage"]:
            break
        cursor = repo_conn["pageInfo"]["endCursor"]

    return byte_totals, repo_counts, gh_colors


def render_header_svg(
    user: str,
    profile: dict,
    top_langs: list,
    total_repos: int,
    total_stars: int,
    contrib_total: int,
) -> None:
    display_name = html.escape(trunc(profile.get("name") or user, 28))
    bio = trunc(profile.get("bio") or "Full-Stack Developer • AI & ML Engineer", 54)
    bio_esc = html.escape(bio)
    blog = re.sub(
        r"^https?://", "", (profile.get("blog") or f"github.com/{user}").strip()
    ).rstrip("/")
    followers = profile.get("followers", 0)
    top3 = ", ".join(name for name, _ in top_langs[:3]) or "TypeScript, Python"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 280" width="900" height="280" fill="none">
  <style>
    .brand {{ font: 700 11px "Fira Code", Consolas, monospace; fill: #14B8A6; letter-spacing: 2px; }}
    .h1 {{ font: 800 38px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; letter-spacing: -0.8px; }}
    .sub {{ font: 400 15px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #94A3B8; }}
    .meta {{ font: 500 12px "Fira Code", Consolas, monospace; fill: #64748B; }}
    .btn-pri {{ font: 700 12.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #05080F; }}
    .btn-sec {{ font: 600 12.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #E2E8F0; }}
    .stat-v {{ font: 800 20px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }}
    .stat-k {{ font: 600 10px "Fira Code", Consolas, monospace; fill: #64748B; letter-spacing: 1px; }}
    .pulse {{ animation: glow 2.8s ease-in-out infinite; }}
    @keyframes glow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
  </style>
  <defs>
    <linearGradient id="ws-bg" x1="0" y1="0" x2="900" y2="280" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#05080F" />
      <stop offset="50%" stop-color="#0A101F" />
      <stop offset="100%" stop-color="#070B14" />
    </linearGradient>
    <radialGradient id="ws-glow1" cx="180" cy="70" r="280" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#14B8A6" stop-opacity="0.18" />
      <stop offset="100%" stop-color="#14B8A6" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="ws-glow2" cx="760" cy="210" r="260" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#8B5CF6" stop-opacity="0.16" />
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="ws-cta" x1="0" y1="0" x2="170" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#14B8A6" />
      <stop offset="100%" stop-color="#38BDF8" />
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="898" height="278" rx="18" fill="url(#ws-bg)" stroke="#1E293B" stroke-width="1.5" />
  <rect x="2" y="2" width="896" height="276" rx="17" fill="url(#ws-glow1)" />
  <rect x="2" y="2" width="896" height="276" rx="17" fill="url(#ws-glow2)" />

  <!-- Top eyebrow -->
  <circle cx="44" cy="44" r="4" fill="#14B8A6" class="pulse" />
  <text x="58" y="48" class="brand">SAIVORTEX  //  {html.escape(user.upper())}</text>

  <!-- Main Headline -->
  <text x="40" y="102" class="h1">{display_name}</text>
  <text x="40" y="134" class="sub">{bio_esc}</text>
  <text x="40" y="160" class="meta">Core stack: {html.escape(top3)}  •  {followers} followers</text>

  <!-- Website CTA Buttons -->
  <rect x="40" y="190" width="164" height="38" rx="10" fill="url(#ws-cta)" />
  <text x="122" y="213" text-anchor="middle" class="btn-pri">Visit {html.escape(trunc(blog, 16))} ↗</text>

  <rect x="216" y="190" width="146" height="38" rx="10" fill="#0F172A" stroke="#334155" stroke-width="1.2" />
  <text x="289" y="213" text-anchor="middle" class="btn-sec">Explore Work ↓</text>

  <!-- Right-side Floating Glass Metrics -->
  <rect x="572" y="34" width="290" height="212" rx="14" fill="#0B1120" fill-opacity="0.82" stroke="#1E293B" stroke-width="1.2" />
  <line x1="592" y1="104" x2="842" y2="104" stroke="#1E293B" stroke-width="1" />
  <line x1="592" y1="174" x2="842" y2="174" stroke="#1E293B" stroke-width="1" />
  <line x1="717" y1="50" x2="717" y2="230" stroke="#1E293B" stroke-width="1" />

  <text x="600" y="64" class="stat-k">REPOSITORIES</text>
  <text x="600" y="90" class="stat-v">{total_repos}</text>

  <text x="735" y="64" class="stat-k">CONTRIBUTIONS</text>
  <text x="735" y="90" class="stat-v" style="fill:#14B8A6">{contrib_total:,}</text>

  <text x="600" y="134" class="stat-k">TOTAL STARS</text>
  <text x="600" y="160" class="stat-v" style="fill:#FACC15">★ {total_stars}</text>

  <text x="735" y="134" class="stat-k">LANGUAGES</text>
  <text x="735" y="160" class="stat-v" style="fill:#38BDF8">{len(top_langs)}</text>

  <text x="600" y="204" class="stat-k">FOCUS</text>
  <text x="600" y="226" class="btn-sec">Full-Stack &amp; AI</text>

  <text x="735" y="204" class="stat-k">STATUS</text>
  <text x="735" y="226" class="btn-sec" style="fill:#4ADE80">● Shipping</text>
</svg>
"""
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/header.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def render_about_bento_svg(user: str, profile: dict, total_repos: int) -> None:
    bio = trunc(
        profile.get("bio")
        or "Multidisciplinary developer, UI/UX designer & founder of SaiVortex.",
        74,
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 212" width="900" height="212" fill="none">
  <style>
    .eyebrow {{ font: 700 10.5px "Fira Code", Consolas, monospace; fill: #14B8A6; letter-spacing: 1.4px; }}
    .h2 {{ font: 700 18px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }}
    .body {{ font: 400 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #94A3B8; }}
    .c-title {{ font: 700 13.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }}
    .c-sub {{ font: 400 11.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #94A3B8; }}
  </style>
  <defs>
    <linearGradient id="ab-bg" x1="0" y1="0" x2="430" y2="210" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#070B14" />
      <stop offset="100%" stop-color="#0F172A" />
    </linearGradient>
  </defs>

  <!-- Left Bio Card -->
  <rect x="1" y="1" width="436" height="210" rx="14" fill="url(#ab-bg)" stroke="#1E293B" stroke-width="1.5" />
  <text x="26" y="34" class="eyebrow">01 / ABOUT &amp; PHILOSOPHY</text>
  <text x="26" y="64" class="h2">Logic meets pixel-perfect craft.</text>
  <text x="26" y="96" class="body">{html.escape(bio[:48])}</text>
  <text x="26" y="116" class="body">{html.escape(bio[48:]) if len(bio) > 48 else "Building scalable web systems, AI tools &amp; clean UI."}</text>
  <line x1="26" y1="142" x2="410" y2="142" stroke="#1E293B" stroke-width="1" />
  <text x="26" y="168" class="body">🎓 B.Tech in AI &amp; ML  •  Founder @ SaiVortex</text>
  <text x="26" y="190" class="body">⚡ {total_repos} public &amp; private repositories shipped</text>

  <!-- Right 2x2 Capabilities Bento -->
  <rect x="453" y="1" width="216" height="98" rx="12" fill="#0A101F" stroke="#1E293B" stroke-width="1.2" />
  <rect x="453" y="18" width="3" height="64" rx="1.5" fill="#14B8A6" />
  <text x="472" y="38" class="c-title">Full-Stack Web</text>
  <text x="472" y="60" class="c-sub">Next.js, React, Svelte,</text>
  <text x="472" y="78" class="c-sub">TypeScript &amp; Node.js</text>

  <rect x="683" y="1" width="216" height="98" rx="12" fill="#0A101F" stroke="#1E293B" stroke-width="1.2" />
  <rect x="683" y="18" width="3" height="64" rx="1.5" fill="#8B5CF6" />
  <text x="702" y="38" class="c-title">AI &amp; ML Systems</text>
  <text x="702" y="60" class="c-sub">Python, RAG pipelines,</text>
  <text x="702" y="78" class="c-sub">automation &amp; agents</text>

  <rect x="453" y="113" width="216" height="98" rx="12" fill="#0A101F" stroke="#1E293B" stroke-width="1.2" />
  <rect x="453" y="130" width="3" height="64" rx="1.5" fill="#38BDF8" />
  <text x="472" y="150" class="c-title">UI/UX &amp; Brand</text>
  <text x="472" y="172" class="c-sub">Design systems, Figma,</text>
  <text x="472" y="190" class="c-sub">motion &amp; Tailwind CSS</text>

  <rect x="683" y="113" width="216" height="98" rx="12" fill="#0A101F" stroke="#1E293B" stroke-width="1.2" />
  <rect x="683" y="130" width="3" height="64" rx="1.5" fill="#FACC15" />
  <text x="702" y="150" class="c-title">Cloud &amp; IoT</text>
  <text x="702" y="172" class="c-sub">Docker, Firebase, Vercel,</text>
  <text x="702" y="190" class="c-sub">hardware integration</text>
</svg>
"""
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/about-bento.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def render_tech_stack_svg(
    all_langs: list, lang_repo_counts: Counter, gh_colors: dict
) -> None:
    items = [
        (name, lang_repo_counts.get(name, 0))
        for name, _ in all_langs
        if name not in ("Other", "Code")
    ]
    if not items:
        items = [("Code", 1)]

    cols = 4
    rows = (len(items) + cols - 1) // cols
    card_w, card_h = 206, 46
    gap_x, gap_y = 14, 12
    pad_x, pad_y = 18, 22
    total_h = pad_y * 2 + rows * card_h + max(0, rows - 1) * gap_y

    cards = []
    for idx, (lang_name, cnt) in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad_x + c * (card_w + gap_x)
        y = pad_y + r * (card_h + gap_y)
        _, fallback_col = get_lang_style(lang_name)
        lcol = gh_colors.get(lang_name, fallback_col)
        cards.append(
            f'  <rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="10" fill="#0B1120" stroke="#1E293B" stroke-width="1.2" />'
        )
        cards.append(
            f'  <circle cx="{x + 18}" cy="{y + 23}" r="5" fill="#{lcol}" />'
        )
        cards.append(
            f'  <text x="{x + 32}" y="{y + 27}" class="t-name">{html.escape(trunc(lang_name, 14))}</text>'
        )
        cards.append(
            f'  <text x="{x + card_w - 14}" y="{y + 27}" text-anchor="end" class="t-cnt">{cnt} repos</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {total_h}" width="900" height="{total_h}" fill="none">
  <style>
    .t-name {{ font: 700 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }}
    .t-cnt {{ font: 600 11px "Fira Code", Consolas, monospace; fill: #64748B; }}
  </style>
  <rect x="1" y="1" width="898" height="{total_h - 2}" rx="14" fill="#05080F" stroke="#1E293B" stroke-width="1.5" />
{chr(10).join(cards)}
</svg>
"""
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/tech-stack.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def render_section_headers(total_repos: int, top_count: int, stack_count: int) -> None:
    sections = [
        ("section-01.svg", "01 / ABOUT", "Who I Am & What I Build", "SAIVORTEX", "#14B8A6"),
        ("section-02.svg", "02 / FEATURED WORK", "Latest Active Projects", f"{top_count} LIVE", "#38BDF8"),
        ("section-03.svg", "03 / ARCHIVE", "Public & Private Repository Index", f"{total_repos} REPOS", "#8B5CF6"),
        ("section-04.svg", "04 / TECH STACK", "Languages & Contribution Telemetry", f"{stack_count} LANGUAGES", "#FACC15"),
    ]
    os.makedirs(".github/assets", exist_ok=True)
    for fname, eyebrow, title, tag, accent in sections:
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 58" width="900" height="58" fill="none">
  <style>
    .eyebrow {{ font: 700 10.5px "Fira Code", Consolas, monospace; fill: {accent}; letter-spacing: 1.5px; }}
    .title {{ font: 800 20px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; letter-spacing: -0.3px; }}
    .tag {{ font: 600 10.5px "Fira Code", Consolas, monospace; fill: #94A3B8; letter-spacing: 0.8px; }}
  </style>
  <text x="2" y="16" class="eyebrow">{html.escape(eyebrow)}</text>
  <text x="2" y="42" class="title">{html.escape(title)}</text>
  <rect x="768" y="16" width="130" height="24" rx="12" fill="#0B1120" stroke="#1E293B" stroke-width="1.2" />
  <circle cx="784" cy="28" r="3.5" fill="{accent}" />
  <text x="838" y="32" text-anchor="middle" class="tag">{html.escape(tag)}</text>
  <line x1="0" y1="55" x2="900" y2="55" stroke="#1E293B" stroke-width="1.5" />
  <line x1="0" y1="55" x2="120" y2="55" stroke="{accent}" stroke-width="2" />
</svg>
"""
        with open(f".github/assets/{fname}", "w", encoding="utf-8") as f:
            f.write(svg)


def render_footer_svg(user: str, synced_at: str) -> None:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 74" width="900" height="74" fill="none">
  <style>
    .brand {{ font: 700 12px "Fira Code", Consolas, monospace; fill: #F8FAFC; letter-spacing: 1px; }}
    .ft {{ font: 500 11.5px "Fira Code", Consolas, monospace; fill: #64748B; }}
  </style>
  <rect x="1" y="1" width="898" height="72" rx="14" fill="#05080F" stroke="#1E293B" stroke-width="1.5" />
  <circle cx="28" cy="37" r="4" fill="#14B8A6" />
  <text x="42" y="41" class="brand">SAIVORTEX // {html.escape(user.upper())}</text>
  <text x="872" y="41" text-anchor="end" class="ft">Auto-synced via GitHub Actions  •  {html.escape(synced_at)}</text>
</svg>
"""
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/footer.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def render_project_card_svg(r: dict, idx: int) -> None:
    is_priv = bool(r.get("private"))
    name = html.escape(trunc(r["name"], 26))
    fallback_desc = "Private repository" if is_priv else "No description provided"
    desc = html.escape(trunc(r.get("description") or fallback_desc, 52))
    lang = r.get("language") or ("Code" if is_priv else "Markdown")
    _, color = get_lang_style(lang)
    lang_esc = html.escape(trunc(lang, 14))
    stars = r.get("stargazers_count", 0)
    dt = html.escape(format_date_plain(r.get("pushed_at", "")))
    vis_text = "PRIVATE" if is_priv else "PUBLIC"
    vis_color = "#8B5CF6" if is_priv else "#14B8A6"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 144" width="440" height="144" fill="none">
  <style>
    .name {{ font: 700 17px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }}
    .desc {{ font: 400 12.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #94A3B8; }}
    .vis {{ font: 700 10px "Fira Code", Consolas, monospace; fill: {vis_color}; letter-spacing: 0.8px; }}
    .meta {{ font: 600 11.5px "Fira Code", Consolas, monospace; fill: #E2E8F0; }}
    .star {{ font: 600 12px "Fira Code", Consolas, monospace; fill: #FACC15; }}
    .date {{ font: 500 11.5px "Fira Code", Consolas, monospace; fill: #64748B; }}
  </style>
  <rect x="1" y="1" width="438" height="142" rx="14" fill="#070B14" stroke="#1E293B" stroke-width="1.5" />
  <rect x="1" y="18" width="3.5" height="108" rx="1.75" fill="{vis_color}" />
  <text x="22" y="38" class="name">{name}</text>
  <rect x="348" y="21" width="74" height="22" rx="6" fill="{vis_color}" fill-opacity="0.14" stroke="{vis_color}" stroke-opacity="0.45" />
  <text x="385" y="36" text-anchor="middle" class="vis">{vis_text}</text>
  <text x="22" y="68" class="desc">{desc}</text>
  <line x1="22" y1="94" x2="418" y2="94" stroke="#1E293B" stroke-width="1" />
  <circle cx="28" cy="118" r="4.5" fill="#{color}" />
  <text x="40" y="122" class="meta">{lang_esc}</text>
  <text x="200" y="122" class="star">★ {stars}</text>
  <text x="418" y="122" text-anchor="end" class="date">{dt}</text>
</svg>
"""
    out_path = f".github/assets/project-{idx + 1}.svg"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def render_repo_table_svg(items: list, out_path: str, is_private: bool = False) -> None:
    row_h = 36
    header_h = 42
    rows = items or [
        {
            "name": "None",
            "description": "No repositories found",
            "language": "—",
            "stargazers_count": 0,
            "pushed_at": "",
        }
    ]
    total_h = header_h + len(rows) * row_h + 6

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {total_h}" width="900" height="{total_h}" fill="none">',
        "  <style>",
        '    .th { font: 700 11.5px "Fira Code", Consolas, monospace; fill: #14B8A6; letter-spacing: 0.7px; }',
        '    .repo { font: 700 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }',
        '    .desc { font: 400 12px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #94A3B8; }',
        '    .lang { font: 600 11px "Fira Code", Consolas, monospace; fill: #E2E8F0; }',
        '    .star { font: 600 12px "Fira Code", Consolas, monospace; fill: #FACC15; }',
        '    .date { font: 500 11.5px "Fira Code", Consolas, monospace; fill: #64748B; }',
        "  </style>",
        f'  <rect x="1" y="1" width="898" height="{total_h - 2}" rx="14" fill="#05080F" stroke="#1E293B" stroke-width="1.5" />',
        f'  <rect x="2" y="2" width="896" height="{header_h - 2}" rx="12" fill="#0B1120" />',
        '  <line x1="2" y1="42" x2="898" y2="42" stroke="#1E293B" stroke-width="1" />',
        '  <text x="20" y="26" class="th">REPOSITORY</text>',
        '  <text x="255" y="26" class="th">DESCRIPTION</text>',
        '  <text x="645" y="26" text-anchor="middle" class="th">LANGUAGE</text>',
        '  <text x="750" y="26" text-anchor="middle" class="th">STARS</text>',
        '  <text x="840" y="26" text-anchor="middle" class="th">LAST ACTIVE</text>',
    ]

    for idx, r in enumerate(rows):
        y = header_h + idx * row_h
        if idx % 2 == 1:
            lines.append(
                f'  <rect x="4" y="{y}" width="892" height="{row_h}" fill="#0B1120" fill-opacity="0.6" />'
            )
        if idx < len(rows) - 1:
            lines.append(
                f'  <line x1="12" y1="{y + row_h}" x2="888" y2="{y + row_h}" stroke="#1E293B" stroke-width="0.8" />'
            )

        prefix = "🔒 " if is_private else ""
        name = html.escape(trunc(prefix + r["name"], 28))
        fallback_desc = "Private project" if is_private else "—"
        desc = html.escape(trunc(r.get("description") or fallback_desc, 48))
        lang = r.get("language") or ("Code" if is_private else "Markdown")
        _, color = get_lang_style(lang)
        lang_esc = html.escape(trunc(lang, 12))
        stars = r.get("stargazers_count", 0)
        dt = html.escape(format_date_plain(r.get("pushed_at", "")))

        ty = y + 23
        lines.append(f'  <text x="20" y="{ty}" class="repo">{name}</text>')
        lines.append(f'  <text x="255" y="{ty}" class="desc">{desc}</text>')
        lines.append(
            f'  <rect x="595" y="{y + 8}" width="100" height="20" rx="5" fill="#0B1120" stroke="#{color}" stroke-opacity="0.6" stroke-width="1" />'
        )
        lines.append(f'  <circle cx="607" cy="{y + 18}" r="3.5" fill="#{color}" />')
        lines.append(
            f'  <text x="650" y="{y + 22}" text-anchor="middle" class="lang">{lang_esc}</text>'
        )
        lines.append(
            f'  <text x="750" y="{ty}" text-anchor="middle" class="star">★ {stars}</text>'
        )
        lines.append(
            f'  <text x="840" y="{ty}" text-anchor="middle" class="date">{dt}</text>'
        )

    lines.append("</svg>")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def render_dashboard_svg(
    all_owned: list,
    public_repos: list,
    private_repos: list,
    total_stars: int,
    top_langs: list,
    lang_repo_counts: Counter,
    gh_colors: dict,
) -> None:
    top_lang_name, _ = top_langs[0] if top_langs else ("Code", 0)
    top_lang_n = lang_repo_counts.get(top_lang_name, 0)
    total_all = len(all_owned) or 1
    total_lang_weight = sum(cnt for _, cnt in top_langs) or 1

    bar_w = 852
    bx = 24
    lx = 24
    bar_segs = []
    legend_items = []
    for lang_name, cnt in top_langs[:5]:
        _, fallback_col = get_lang_style(lang_name)
        lcol = gh_colors.get(lang_name, fallback_col)
        seg_w = max(8, round((cnt / total_lang_weight) * bar_w))
        if bx + seg_w > 24 + bar_w:
            seg_w = (24 + bar_w) - bx
        bar_segs.append(
            f'  <rect x="{bx}" y="102" width="{seg_w}" height="8" rx="3" fill="#{lcol}" />'
        )
        bx += seg_w + 2
        pct = round((cnt / total_lang_weight) * 100)
        legend_items.append(f'  <circle cx="{lx}" cy="126" r="4" fill="#{lcol}" />')
        legend_items.append(
            f'  <text x="{lx + 10}" y="130" class="leg">{html.escape(trunc(lang_name, 12))} {pct}%</text>'
        )
        lx += 165

    dash_svg = "\n".join(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 148" width="900" height="148" fill="none">',
            "  <style>",
            '    .k-lbl { font: 600 10.5px "Fira Code", Consolas, monospace; fill: #64748B; letter-spacing: 0.8px; }',
            '    .k-val { font: 800 24px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }',
            '    .k-sub { font: 500 11px "Fira Code", Consolas, monospace; fill: #64748B; }',
            '    .leg { font: 600 11px "Fira Code", Consolas, monospace; fill: #CBD5E1; }',
            "  </style>",
            '  <rect x="1" y="1" width="898" height="146" rx="14" fill="#05080F" stroke="#1E293B" stroke-width="1.5" />',
            '  <rect x="16" y="14" width="206" height="72" rx="10" fill="#0B1120" stroke="#1E293B" stroke-width="1" />',
            '  <text x="32" y="34" class="k-lbl">TOTAL REPOS</text>',
            f'  <text x="32" y="64" class="k-val">{len(all_owned)}</text>',
            f'  <text x="32" y="79" class="k-sub">{len(public_repos)} pub • {len(private_repos)} priv</text>',
            '  <rect x="236" y="14" width="206" height="72" rx="10" fill="#0B1120" stroke="#1E293B" stroke-width="1" />',
            '  <text x="252" y="34" class="k-lbl">VISIBILITY SPLIT</text>',
            f'  <text x="252" y="64" class="k-val">{round((len(public_repos) / total_all) * 100)}% / {round((len(private_repos) / total_all) * 100)}%</text>',
            '  <text x="252" y="79" class="k-sub">public vs private</text>',
            '  <rect x="456" y="14" width="206" height="72" rx="10" fill="#0B1120" stroke="#1E293B" stroke-width="1" />',
            '  <text x="472" y="34" class="k-lbl">TOTAL STARS</text>',
            f'  <text x="472" y="64" class="k-val" style="fill:#FACC15">★ {total_stars}</text>',
            '  <text x="472" y="79" class="k-sub">across all repos</text>',
            '  <rect x="676" y="14" width="208" height="72" rx="10" fill="#0B1120" stroke="#1E293B" stroke-width="1" />',
            '  <text x="692" y="34" class="k-lbl">TOP LANGUAGE</text>',
            f'  <text x="692" y="64" class="k-val" style="fill:#14B8A6">{html.escape(trunc(top_lang_name, 11))}</text>',
            f'  <text x="692" y="79" class="k-sub">{top_lang_n} repositories</text>',
            '  <rect x="24" y="102" width="852" height="8" rx="4" fill="#0B1120" />',
            *bar_segs,
            *legend_items,
            "</svg>",
        ]
    )
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/dashboard-stats.svg", "w", encoding="utf-8") as f:
        f.write(dash_svg + "\n")


def render_code_pet_svg(
    user: str, contrib: dict, all_langs: list, gh_colors: dict
) -> None:
    total = contrib["total"]
    active_w = contrib["active_weeks"]
    total_w = contrib["total_weeks"] or 52
    streak = contrib["streak_weeks"]
    quiet = contrib["quiet_days"]

    if quiet >= 14:
        stage = "sleeping"
        aura_col = "#64748B"
        badge_bg, badge_txt = "#1E293B", "#94A3B8"
        status_label = f"SLEEPING • {quiet}D QUIET"
    elif active_w >= 52:
        stage = "vivid"
        aura_col = "#FACC15"
        badge_bg, badge_txt = "#422006", "#FACC15"
        status_label = f"VIVID • {streak}/13 STREAK"
    elif streak >= 13:
        stage = "energized"
        aura_col = "#14B8A6"
        badge_bg, badge_txt = "#042F2E", "#2DD4BF"
        status_label = f"ENERGIZED • {streak}/13"
    else:
        stage = "adult"
        aura_col = "#14B8A6"
        badge_bg, badge_txt = "#042F2E", "#2DD4BF"
        status_label = f"STREAK {streak}/13"

    pill_langs = [l for l, _ in all_langs if l not in ("Other", "Code")]
    per_row = 7
    rows_of_pills = [
        pill_langs[i : i + per_row] for i in range(0, len(pill_langs), per_row)
    ] or [[]]
    extra_rows = max(0, len(rows_of_pills) - 1)
    sky_h = 332 + extra_rows * 32
    total_h = 440 + extra_rows * 32

    pills = []
    for r_idx, row_langs in enumerate(rows_of_pills):
        py = 304 + r_idx * 32
        pw = 108
        gap = 8
        row_w = len(row_langs) * pw + max(0, len(row_langs) - 1) * gap
        px = (900 - row_w) // 2
        for lang_name in row_langs:
            _, fallback_col = get_lang_style(lang_name)
            lcol = gh_colors.get(lang_name, fallback_col)
            pills.append(
                f'  <rect x="{px}" y="{py}" width="{pw}" height="24" rx="12" fill="#05080F" fill-opacity="0.9" stroke="#{lcol}" stroke-opacity="0.75" stroke-width="1.2" />'
            )
            pills.append(
                f'  <circle cx="{px + 14}" cy="{py + 12}" r="4" fill="#{lcol}" />'
            )
            pills.append(
                f'  <text x="{px + 60}" y="{py + 16}" text-anchor="middle" class="pill">{html.escape(trunc(lang_name, 11))}</text>'
            )
            px += pw + gap

    bottom_y = sky_h + 26
    blocks = []
    bx = 584
    for i in range(13):
        fill = "#14B8A6" if i < streak else "#0B1120"
        stroke = "#2DD4BF" if i < streak else "#1E293B"
        blocks.append(
            f'  <rect x="{bx}" y="{bottom_y + 16}" width="18" height="14" rx="3.5" fill="{fill}" stroke="{stroke}" stroke-width="1" />'
        )
        bx += 22

    eyes = (
        '    <path d="M428 206 Q435 212 442 206" stroke="#0F172A" stroke-width="3" stroke-linecap="round" />\n'
        '    <path d="M458 206 Q465 212 472 206" stroke="#0F172A" stroke-width="3" stroke-linecap="round" />\n'
        '    <text x="504" y="166" class="zzz">Zzz</text>'
        if stage == "sleeping"
        else '    <circle cx="435" cy="204" r="9" fill="#FFFFFF" /><circle cx="437" cy="204" r="5" fill="#0F172A" /><circle cx="439" cy="202" r="1.8" fill="#FFFFFF" />\n'
        '    <circle cx="465" cy="204" r="9" fill="#FFFFFF" /><circle cx="467" cy="204" r="5" fill="#0F172A" /><circle cx="469" cy="202" r="1.8" fill="#FFFFFF" />'
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {total_h}" width="900" height="{total_h}" fill="none">
  <style>
    .top-lbl {{ font: 600 12px "Fira Code", Consolas, monospace; fill: #14B8A6; letter-spacing: 1.4px; }}
    .badge-txt {{ font: 700 11px "Fira Code", Consolas, monospace; fill: {badge_txt}; letter-spacing: 0.8px; }}
    .pill {{ font: 600 11px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #E2E8F0; }}
    .big-num {{ font: 800 30px Georgia, "Times New Roman", serif; font-style: italic; fill: #F8FAFC; }}
    .sub-txt {{ font: 500 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #94A3B8; }}
    .dim-txt {{ font: 500 12px "Fira Code", Consolas, monospace; fill: #64748B; }}
    .stk-lbl {{ font: 600 11px "Fira Code", Consolas, monospace; fill: #94A3B8; letter-spacing: 1.1px; }}
    .zzz {{ font: 700 14px "Fira Code", Consolas, monospace; fill: #94A3B8; animation: float 2.4s ease-in-out infinite; }}
    .pet {{ animation: bob 3s ease-in-out infinite; }}
    .star {{ animation: twinkle 3.2s ease-in-out infinite; }}
    @keyframes bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-6px); }} }}
    @keyframes float {{ 0%, 100% {{ opacity: 0.35; transform: translateY(0px); }} 50% {{ opacity: 1; transform: translateY(-6px); }} }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: 0.3; }} 50% {{ opacity: 1; }} }}
  </style>
  <defs>
    <linearGradient id="pet-outer" x1="0" y1="0" x2="900" y2="{total_h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#05080F" />
      <stop offset="100%" stop-color="#0A101F" />
    </linearGradient>
    <radialGradient id="pet-sky" cx="450" cy="180" r="420" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0F2633" />
      <stop offset="100%" stop-color="#05080F" />
    </radialGradient>
    <radialGradient id="pet-body" cx="440" cy="194" r="85" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#2DD4BF" />
      <stop offset="60%" stop-color="#0D9488" />
      <stop offset="100%" stop-color="#115E59" />
    </radialGradient>
  </defs>

  <rect x="1" y="1" width="898" height="{total_h - 2}" rx="18" fill="url(#pet-outer)" stroke="#1E293B" stroke-width="1.5" />
  <rect x="18" y="18" width="864" height="{sky_h}" rx="14" fill="url(#pet-sky)" stroke="#1E293B" stroke-width="1" />

  <circle cx="140" cy="90" r="2" fill="#14B8A6" class="star" />
  <circle cx="240" cy="145" r="2.5" fill="#FACC15" class="star" />
  <circle cx="710" cy="95" r="2.2" fill="#38BDF8" class="star" />
  <circle cx="770" cy="175" r="1.8" fill="#8B5CF6" class="star" />
  <circle cx="185" cy="240" r="1.8" fill="#14B8A6" class="star" />
  <circle cx="660" cy="260" r="2.2" fill="#FACC15" class="star" />

  <text x="40" y="50" class="top-lbl">SAIVORTEX TELEMETRY  •  @{html.escape(user.upper())}</text>
  <rect x="706" y="32" width="154" height="24" rx="12" fill="{badge_bg}" stroke="{badge_txt}" stroke-opacity="0.45" />
  <text x="783" y="48" text-anchor="middle" class="badge-txt">{html.escape(status_label)}</text>

  <path d="M18 {sky_h - 32} Q450 {sky_h - 76} 882 {sky_h - 32} L882 {sky_h + 4} Q882 {sky_h + 18} 868 {sky_h + 18} L32 {sky_h + 18} Q18 {sky_h + 18} 18 {sky_h + 4} Z" fill="#05080F" fill-opacity="0.85" />
  <ellipse cx="450" cy="276" rx="68" ry="12" fill="#020617" fill-opacity="0.7" />

  <g class="pet">
    <circle cx="450" cy="212" r="70" fill="{aura_col}" fill-opacity="0.14" stroke="{aura_col}" stroke-opacity="0.22" stroke-width="1.5" />
    <path d="M432 156 Q420 126 406 116" stroke="#14B8A6" stroke-width="4" stroke-linecap="round" />
    <circle cx="404" cy="114" r="7" fill="#38BDF8" />
    <path d="M468 156 Q480 126 494 116" stroke="#14B8A6" stroke-width="4" stroke-linecap="round" />
    <circle cx="496" cy="114" r="7" fill="#8B5CF6" />
    <path d="M506 226 Q536 220 534 196" stroke="#0D9488" stroke-width="11" stroke-linecap="round" />
    <ellipse cx="412" cy="170" rx="14" ry="20" transform="rotate(-15 412 170)" fill="#0D9488" />
    <ellipse cx="488" cy="170" rx="14" ry="20" transform="rotate(15 488 170)" fill="#0D9488" />
    <ellipse cx="450" cy="214" rx="60" ry="54" fill="url(#pet-body)" />
    <ellipse cx="450" cy="230" rx="40" ry="30" fill="#99F6E4" fill-opacity="0.22" />
    <ellipse cx="428" cy="268" rx="13" ry="7" fill="#115E59" />
    <ellipse cx="472" cy="268" rx="13" ry="7" fill="#115E59" />
    <ellipse cx="416" cy="219" rx="8" ry="4.5" fill="#F472B6" fill-opacity="0.5" />
    <ellipse cx="484" cy="219" rx="8" ry="4.5" fill="#F472B6" fill-opacity="0.5" />
    <path d="M442 218 Q450 226 458 218" stroke="#0F172A" stroke-width="3" stroke-linecap="round" />
{eyes}
  </g>

{chr(10).join(pills)}

  <text x="34" y="{bottom_y + 20}" class="big-num">{total:,}</text>
  <text x="128" y="{bottom_y + 19}" class="sub-txt">contributions this year • {stage}</text>
  <text x="34" y="{bottom_y + 44}" class="dim-txt">{active_w}/{total_w} active weeks • {len(pill_langs)} languages used</text>

  <text x="584" y="{bottom_y + 6}" class="stk-lbl">STREAK {streak}/13 WEEKS</text>
{chr(10).join(blocks)}
  <text x="866" y="{bottom_y + 46}" text-anchor="end" class="dim-txt">github-actions • live</text>
</svg>
"""
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/code-pet.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def build_header_links_md(user: str, profile: dict) -> str:
    blog = (profile.get("blog") or "").strip()
    href = (
        blog
        if blog.startswith(("http://", "https://"))
        else (f"https://{blog}" if blog else f"https://github.com/{user}")
    )
    return (
        "<!-- HEADER_LINKS:START -->\n"
        '<p align="center">\n'
        '  <a href="#about"><b>About</b></a> &nbsp;·&nbsp;\n'
        '  <a href="#projects"><b>Projects</b></a> &nbsp;·&nbsp;\n'
        '  <a href="#stack"><b>Tech Stack</b></a> &nbsp;·&nbsp;\n'
        '  <a href="#repositories"><b>Repositories</b></a> &nbsp;·&nbsp;\n'
        f'  <a href="{html.escape(href)}"><b>saivortex.web.app ↗</b></a>\n'
        "</p>\n"
        "<!-- HEADER_LINKS:END -->"
    )


def main() -> None:
    token = os.environ["GH_TOKEN"]
    user = os.environ["USERNAME"]
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }

    try:
        profile = fetch_json("https://api.github.com/user", headers)
    except Exception:
        profile = fetch_json(f"https://api.github.com/users/{user}", headers)

    repos = []
    page = 1
    while True:
        url = f"https://api.github.com/user/repos?affiliation=owner&per_page=100&page={page}&sort=pushed"
        data = fetch_json(url, headers)
        if not data:
            break
        repos.extend(data)
        page += 1

    repos.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
    all_owned = [r for r in repos if r["name"] != user]
    public_repos = [r for r in all_owned if not r["private"]]
    private_repos = [r for r in all_owned if r["private"]]
    total_stars = sum(r["stargazers_count"] for r in repos)

    try:
        byte_totals, lang_repo_counts, gh_colors = fetch_all_repo_languages_graphql(
            user, headers
        )
        all_langs_by_bytes = byte_totals.most_common()
    except Exception:
        lang_repo_counts = Counter((r.get("language") or "Other") for r in all_owned)
        all_langs_by_bytes = lang_repo_counts.most_common()
        gh_colors = {}

    top_langs = all_langs_by_bytes or lang_repo_counts.most_common()

    try:
        contrib = fetch_contributions_graphql(user, headers)
    except Exception:
        contrib = {
            "total": len(all_owned),
            "active_weeks": min(52, len(all_owned)),
            "total_weeks": 52,
            "streak_weeks": 1,
            "quiet_days": 0,
        }

    synced_at = datetime.now(timezone.utc).strftime("%b %d, %Y %H:%M UTC")
    render_header_svg(
        user, profile, top_langs, len(all_owned), total_stars, contrib["total"]
    )
    render_about_bento_svg(user, profile, len(all_owned))
    render_tech_stack_svg(top_langs, lang_repo_counts, gh_colors)
    render_footer_svg(user, synced_at)
    active_stacks = len([k for k, _ in top_langs if k not in ("Other", "Code")])
    render_section_headers(len(all_owned), min(4, len(all_owned)), active_stacks)
    render_code_pet_svg(user, contrib, top_langs, gh_colors)

    header_links_md = build_header_links_md(user, profile)

    top_all = all_owned[:4]
    while len(top_all) < 4:
        top_all.append(
            {
                "name": user,
                "private": False,
                "description": "",
                "language": "Markdown",
                "stargazers_count": 0,
                "pushed_at": "",
            }
        )

    cards = []
    for idx, r in enumerate(top_all):
        render_project_card_svg(r, idx)
        name = r["name"]
        img_tag = f'<img src=".github/assets/project-{idx + 1}.svg" width="100%" alt="{html.escape(name)}" />'
        inner = (
            img_tag
            if r.get("private")
            else f'<a href="https://github.com/{user}/{name}">{img_tag}</a>'
        )
        cards.append(f'    <td width="50%" align="center">\n      {inner}\n    </td>')

    projects_md = f"""<!-- PROJECTS:START -->
<table width="100%">
  <tr>
{cards[0]}
{cards[1]}
  </tr>
  <tr>
{cards[2]}
{cards[3]}
  </tr>
</table>
<!-- PROJECTS:END -->"""

    render_repo_table_svg(
        public_repos, ".github/assets/public-repos.svg", is_private=False
    )
    render_repo_table_svg(
        private_repos, ".github/assets/private-repos.svg", is_private=True
    )
    render_dashboard_svg(
        all_owned,
        public_repos,
        private_repos,
        total_stars,
        top_langs,
        lang_repo_counts,
        gh_colors,
    )

    repo_list_md = f"""<!-- REPO_LIST:START -->
<details>
  <summary><b>🌐 Public Repositories ({len(public_repos)})</b></summary>
  <br />
  <a href="https://github.com/{user}?tab=repositories">
    <img src=".github/assets/public-repos.svg" width="100%" alt="Public Repositories ({len(public_repos)})" />
  </a>
</details>

<br />

<details>
  <summary><b>🔐 Private Repositories ({len(private_repos)})</b></summary>
  <br />
  <img src=".github/assets/private-repos.svg" width="100%" alt="Private Repositories ({len(private_repos)})" />
</details>
<!-- REPO_LIST:END -->"""

    with open("README.md", "r", encoding="utf-8") as f:
        content = f.read()

    content = re.sub(
        r"<!-- HEADER_LINKS:START -->.*?<!-- HEADER_LINKS:END -->",
        header_links_md,
        content,
        flags=re.S,
    )
    content = re.sub(
        r"<!-- PROJECTS:START -->.*?<!-- PROJECTS:END -->",
        projects_md,
        content,
        flags=re.S,
    )
    content = re.sub(
        r"<!-- REPO_LIST:START -->.*?<!-- REPO_LIST:END -->",
        repo_list_md,
        content,
        flags=re.S,
    )

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    main()
